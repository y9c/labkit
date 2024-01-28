import numpy as np
import pandas as pd
import pyopenms as oms
from scipy.signal import find_peaks


class MSP:
    def __init__(self, mz, intensity):
        if not (
            isinstance(mz, (list, np.ndarray, pd.Series))
            and isinstance(intensity, (list, np.ndarray, pd.Series))
        ):
            raise TypeError("error: both mz and intensity must be a list type")
        if len(mz) != len(intensity):
            raise ValueError("error: mz and intensity must be of equal length")
        self.mz = np.round(np.array(mz), 3)
        self.intensity = np.array(intensity).astype(np.int64)

    def __repr__(self):
        # preview the in two lines
        return f"Peaks:\n    mz = {self.mz}\n    intensity = {self.intensity}"

    def call_peaks(self, height=1500):
        """
        Return Indices of peaks in x that satisfy all given conditions.
        """
        return find_peaks(self.mz, self.intensity)[0]

    def to_dataframe(self):
        """
        Return Peaks as a pandas DataFrame.
        """
        return pd.DataFrame({"mz": self.mz, "intensity": self.intensity})


def read_ms_mzXML(file):
    """
    read_ms_mzXML :: mzXML_file -> Peaks Read mzXML file format and return
    Peaks.
    """
    exp = oms.MSExperiment()
    oms.MzXMLFile().load(file, exp)
    mz, intensity = exp.getSpectrum(0).get_peaks()
    return MSP(mz, intensity)


def read_ms_txt(file):
    """
    read_ms_txt :: file -> Peaks Read raw ms file text format and returns
    Peaks.
    """
    df = pd.read_csv(file, sep=" ", header=None)
    mz = df.iloc[:, 0].to_numpy()
    intensity = df.iloc[:, 1].to_numpy()
    return MSP(mz, intensity)


if __name__ == "__main__":
    test = read_ms_mzXML(
        "./ms_peaks/2024_01_11_Recipe_C_pH_7.3_K2SO3_950_MeNH2HCl_2024_min_20_0_J8_1.mzXML"
    )
    print(test)
