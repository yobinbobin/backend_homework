"""Демонстрация калькулятора и установленной библиотеки NumPy."""

import numpy as np

from calculator import main


if __name__ == "__main__":
    main()
    print("NumPy:", np.array([1, 2, 3]).sum())
