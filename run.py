#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
# Copyright © 2023 Ye Chang yech1990@gmail.com
# Distributed under terms of the GNU license.


import re
import sys

import pandas as pd
import PyPDF2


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


def parse_qc_pdf(pdf_file):
    info = {}
    reader = PyPDF2.PdfReader(pdf_file)
    content = reader.pages[0].extract_text()
    if "5200 Fragment Analyzer" in content:
        instrument = "5200"
    elif "5300 Fragment Analyzer" in content:
        instrument = "5300"
    elif "G2938C" in content:
        instrument = "2100"
    else:
        sys.exit("Unknown instrument")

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

    return (
        pd.DataFrame.from_dict(info, orient="index")
        .rename_axis("sample", axis="index")
        .reset_index()
    )


if __name__ == "__main__":
    pdf_files = sys.argv[1:]
    # pdf_file = "./test/230412-LIU-12s-(1 of 2)_High Sensitivity DNA Assay_DE34903232_2023-04-12_13-10-03.pdf"
    # pdf_file = "./test/230324_He-Wang_17s_QC_only_A.pdf"
    df = pd.concat([parse_qc_pdf(f) for f in pdf_files])
    if df.shape[0] > 0:
        df.to_csv(sys.stdout, sep="\t", index=False)
