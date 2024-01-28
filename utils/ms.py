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
        self.peak = None

    def __repr__(self):
        # preview the in two lines
        return f"Peaks:\n    mz = {self.mz}\n    intensity = {self.intensity}"

    def call_peaks(self, height=1500):
        """
        Return Indices of peaks in x that satisfy all given conditions.
        """
        if self.peak is None:
            idx = find_peaks(self.intensity, height=height)[0]
            self.peak = np.array(list(zip(self.mz[idx], self.intensity[idx])))
        return self.peak

    def group_peaks(self, dist=5):
        """
        group_peaks :: Peaks -> Int -> [Peaks] Returns a group of peaks, each
        grouped of which is within a distance dist of each other.
        """
        if self.peak is None:
            self.peak = self.call_peaks()
        # Sort the array along with their original idx
        sorted_mz_with_idx = [(i, x) for i, (x, _) in enumerate(self.peak)]
        # Initialize the first group
        groups = [[sorted_mz_with_idx[0][0]]]
        # Iterate and group elements
        for idx, x in sorted_mz_with_idx[1:]:
            if x - self.peak[groups[-1][-1]][0] <= dist:
                groups[-1].append(idx)
            else:
                # Start a new group
                groups.append([idx])
        print([self.peak[g] for g in groups])
        return [self.peak[g] for g in groups]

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
