#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
# Copyright © 2023 Ye Chang yech1990@gmail.com
# Distributed under terms of the GNU license.


import io
import os
import re
import sys

import numpy as np
import pypdf
from PIL import Image, ImageDraw, ImageEnhance, ImageFont


def search_patterns(string, patterns):
    for i, pattern in enumerate(patterns):
        m = re.search(pattern, string)
        if m:
            return m, i
    return None, None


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
    m1, _ = search_patterns(
        content,
        [
            r"(?:Region|Fragment) table for sample \d+  :  (?P<name>\S+)\n",
            r"Overall Results for sample \d+  :  (?P<name>\S+)\n",
        ],
    )

    m2, i = search_patterns(
        content,
        [
            r"Smear Analysis (?P<start>\d*\.*\d+) bp to (?P<end>\d*\.*\d+) bp (?P<ngul>\d*\.*\d+) ng/ul (?P<percent>\d*\.*\d+) %Total (?P<nm>\d*\.*\d+) nmole/L (?P<avg>\d*\.*\d+) Avg. Size \(bp\)",
            re.compile(
                r"Conc.\n\[pg/µl\]Molarity\n\[pmol/l\]Co\nlor\n(?P<start>\S+)\s(?P<end>\S+)\s(?:\S+)\s(?P<percent>\S+)\s(?P<avg>\S+)\s(?:\S+)\s(?P<ngul>\S+)\s(?P<nm>.*?)\n",
                re.MULTILINE,
            ),
            r"RNA Concentration: (?P<ngul>[0-9][0-9,.]+) ng/µl",
            r"RNA Concentration: (?P<ngul>[0-9][0-9,.]+) pg/µl",
        ],
    )

    counts = [None, None, None, None, None, None]
    if m2:
        if i == 0:
            counts = [
                int(m2.group("start").replace(",", "")),
                int(m2.group("end").replace(",", "")),
                int(m2.group("avg").replace(",", "")),
                float(m2.group("percent").replace(",", "")),
                round(float(m2.group("ngul").replace(",", "")), 6),
                round(float(m2.group("nm").replace(",", "")), 6),
            ]
        elif i == 1:
            counts = [
                int(m2.group("start").replace(",", "")),
                int(m2.group("end").replace(",", "")),
                int(m2.group("avg").replace(",", "")),
                float(m2.group("percent").replace(",", "")),
                round(float(m2.group("ngul").replace(",", "")) / 1000, 6),
                round(float(m2.group("nm").replace(",", "")) / 1000, 6),
            ]
        elif i == 2:
            counts = [
                None,
                None,
                None,
                None,
                round(float(m2.group("ngul").replace(",", "")), 6),
                None,
            ]
        elif i == 3:
            counts = [
                None,
                None,
                None,
                None,
                round(float(m2.group("ngul").replace(",", "")) / 1000, 6),
                None,
            ]

    if m1:
        name = m1.group("name")
        return name, dict(
            zip(["start", "end", "average", "percent", "ng/ul", "nM"], counts)
        )
    return "", {}


def parse_qc_pdf(pdf_file):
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
    elif "2100 Expert" in content:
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


def white_to_transparency_gradient(img, mode="Light"):
    x = np.asarray(img.convert("RGBA")).copy()
    x[:, :, 3] = (255 - x[:, :, :3].mean(axis=2)).astype(np.uint8)
    if mode == "Dark":
        # invert the image
        x[:, :, :3] = 255 - x[:, :, :3]
    image = Image.fromarray(x)
    # Enhance contrast
    enhancer = ImageEnhance.Contrast(image)
    image = enhancer.enhance(1.5)
    # Enhance brightness
    enhancer = ImageEnhance.Brightness(image)
    image = enhancer.enhance(2)
    return image


def extract_img_pdf(pdf_file, mode="Light", title=False, transparent=True
                    ):
    reader = pypdf.PdfReader(pdf_file)

    for i in range(1, len(reader.pages)):
        page = reader.pages[i]
        content = page.extract_text()
        m = re.search(
            r"(?:Sample|Overall Results for sample \d+\s+):\s+(.*?)\n", content
        )
        if m:
            m = m.group(1)
            output_images = []
            for image_file_object in page.images:
                if image_file_object.name[:2].upper() == "IM" and (
                    image_file_object.name.endswith("png")
                    or image_file_object.name.endswith("jpg")
                ):
                    pil_image = Image.open(io.BytesIO(image_file_object.data))
                    if pil_image.height > 100:
                        output_images.append(pil_image)
                        if len(output_images) >= 2:
                            break
            if len(output_images) >= 2:
                image1, image2 = output_images[:2]
                # Scale the second image to match the height of the first image
                image2 = image2.resize(
                    (
                        int(image2.width * image1.height / image2.height),
                        image1.height,
                    ),
                    Image.Resampling.LANCZOS,
                )
                gap_width = 20
                new_image = Image.new(
                    "RGBA",
                    (image1.width + gap_width + image2.width, image1.height),
                )
                new_image.paste(image1, (0, 0))
                new_image.paste(
                    Image.new("RGBA", (gap_width, image1.height), (256, 256, 256, 0)),
                    (image1.width, 0),
                )
                new_image.paste(image2, (image1.width + gap_width, 0))
            else:
                new_image = output_images[0]
            if transparent:
                new_image = white_to_transparency_gradient(new_image, mode)
            if title:
                ImageDraw.Draw(new_image).text(
                    (new_image.width / 2, 0),
                    m,
                    (119, 119, 119),
                    anchor="ma",
                    font=ImageFont.truetype(
                        os.path.join(
                            os.path.dirname(__file__), "..", "data", "HelveticaNeue.ttf"
                        ),
                        60,
                    ),
                )

            yield m, new_image


def parse_multi_pdf(pdf_files):
    info = parse_qc_pdf(pdf_files[0])
    if len(pdf_files) >= 2:
        for f in pdf_files[1:]:
            for k, v in parse_qc_pdf(f).items():
                info[k].update(v)
    return info


if __name__ == "__main__":
    pdf_files = sys.argv[1:]
    info = parse_multi_pdf(pdf_files)
    print(info)
