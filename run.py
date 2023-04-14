import re
import sys

import pandas as pd
import PyPDF2


def parse_qc_pdf(pdf_file):
    info = {}
    reader = PyPDF2.PdfReader(pdf_file)
    for i in range(len(reader.pages)):
        content = reader.pages[i].extract_text()
        if content.startswith("Sample:"):
            p1 = r"Sample: (.*?)\n"
            m1 = re.search(p1, content)
            p2 = r"Smear Analysis (\d*\.*\d+) bp to (\d*\.*\d+) bp (\d*\.*\d+) ng/ul (\d*\.*\d+) %Total (\d*\.*\d+) nmole/L (\d*\.*\d+) Avg. Size \(bp\)"
            m2 = re.search(p2, content)
            if m1 and m2:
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
                info[m1.group(1)] = d

    pd.DataFrame.from_dict(info, orient="index").rename_axis(
        "sample", axis="index"
    ).reset_index().to_csv(sys.stdout, sep="\t", index=False)


if __name__ == "__main__":
    pdf_file = sys.argv[1]
    parse_qc_pdf(pdf_file)
