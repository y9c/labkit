#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
# Copyright © 2023 Ye Chang yech1990@gmail.com
# Distributed under terms of the GNU license.


import io
import re
import sys

import pypdf
from PIL import Image


def parse_5200(content):
    content = content.lstrip()
    if content.startswith("Sample:"):
        p1 = r"Sample: (.*?)\n"
        m1 = re.search(p1, content)
        p2 = r"Smear Analysis (\d*\.*\d+) bp to (\d*\.*\d+) bp (\d*\.*\d+) ng/ul (\d*\.*\d+) %Total (\d*\.*\d+) nmole/L (\d*\.*\d+) Avg. Size \(bp\)"
        m2 = re.search(p2, content)
        if m1 and m2:
            n = m1.group(1)
            d = dict(
                zip(
                    ["start", "end", "average", "percent", "ng/ul", "nM"],
                    [
                        int(m2.group(1)),
                        int(m2.group(2)),
                        int(m2.group(6)),
                        float(m2.group(4)),
                        float(m2.group(3)),
                        float(m2.group(5)),
                    ],
                )
            )
            return n, d
    return "", {}


def parse_2100(content):
    p1 = r"Region table for sample \d+  :  (\S+)\n"
    m1 = re.search(p1, content)
    p2 = r"Smear Analysis (\d*\.*\d+) bp to (\d*\.*\d+) bp (\d*\.*\d+) ng/ul (\d*\.*\d+) %Total (\d*\.*\d+) nmole/L (\d*\.*\d+) Avg. Size \(bp\)"
    m2 = re.search(p2, content)
    if m2:
        counts = [
            int(m2.group(1)),
            int(m2.group(2)),
            int(m2.group(6)),
            float(m2.group(4)),
            float(m2.group(3)),
            float(m2.group(5)),
        ]
    else:
        p2 = re.compile(
            r"Conc.\n\[pg/µl\]Molarity\n\[pmol/l\]Co\nlor\n(\S+)\s(\S+)\s(\S+)\s(\S+)\s(\S+)\s(\S+)\s(\S+)\s(.*?)\n",
            re.MULTILINE,
        )
        m2 = re.search(p2, content)
        if m2:
            counts = [
                int(m2.group(1).replace(",", "")),
                int(m2.group(2).replace(",", "")),
                int(m2.group(5).replace(",", "")),
                float(m2.group(4).replace(",", "")),
                round(float(m2.group(7).replace(",", "")) / 1000, 6),
                round(float(m2.group(8).replace(",", "")) / 1000, 6),
            ]
    if m1 and m2:
        n = m1.group(1)
        d = dict(
            zip(["start", "end", "average", "percent", "ng/ul", "nM"], counts)
        )
        return n, d
    return "", {}


def parse_qc_pdf(pdf_file):
    print(".......... start")
    info = {}
    reader = pypdf.PdfReader(pdf_file)
    content = reader.pages[0].extract_text()
    if "5200 Fragment Analyzer" in content:
        instrument = "5200"
    elif "5300 Fragment Analyzer" in content:
        instrument = "5300"
    elif "Device Serial #: 3563" in content:
        instrument = "5300"
    elif "Device Serial #: MY" in content:
        instrument = "5300"
    elif "G2938C" in content:
        instrument = "2100"
    else:
        instrument = "5300"
        # sys.exit("Unknown instrument")

    for i in range(1, len(reader.pages)):
        content = reader.pages[i].extract_text()
        if instrument in ["5200", "5300"]:
            n, d = parse_5200(content)
        elif instrument == "2100":
            n, d = parse_2100(content)
        else:
            n, d = "", {}
        if n:
            info[n] = d

    transposed_dict = {}
    for outer_key, inner_dict in info.items():
        for inner_key, value in inner_dict.items():
            transposed_dict.setdefault(inner_key, {})[outer_key] = value

    return transposed_dict


def extract_img_pdf(pdf_file):
    reader = pypdf.PdfReader(pdf_file)

    for i in range(1, len(reader.pages)):
        page = reader.pages[i]
        content = page.extract_text()
        m = re.search(r"Sample: (.*?)\n", content)
        if m:
            m = m.group(1)
        if m:
            for image_file_object in page.images:
                print(image_file_object.name)
                if image_file_object.name[
                    :2
                ].upper() == "IM" and image_file_object.name.endswith("png"):
                    pil_image = Image.open(io.BytesIO(image_file_object.data))
                    yield m, pil_image


def parse_multi_pdf(pdf_files):
    info = parse_qc_pdf(pdf_files[0])
    if len(pdf_files) >= 2:
        for f in pdf_files[1:]:
            for k, v in parse_qc_pdf(f).items():
                info[k].update(v)
    return info


if __name__ == "__main__":
    pdf_files = sys.argv[1:]
    df = parse_multi_pdf(pdf_files)
    if df.shape[0] > 0:
        df.to_csv(sys.stdout, sep="\t", index=False)
