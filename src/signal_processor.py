import numpy as np
import cmath

class SignalProcessor:

    """
    Utility class for signal processing operations, including custom interpolation and FFT.
    """
    
    ################################################################################
    #################### Custom perform_interpolation() Method  ####################
    ################################################################################
    @staticmethod
    def perform_interpolation(datas_1, datas_2, degree):
        # Ensure input datasets have matching dimensions
        if len(datas_1) == len(datas_2) and len(datas_1) >= degree + 1:

            A = np.zeros((len(datas_1), degree + 1)) # Initialize the A matrix as zeros.

            for m, x_m in enumerate(datas_1):

                for n in range(degree + 1):
                    # Fill the A matrix with powers of x
                    A[m, n] = x_m ** (degree - n)

            # Least Squares Solution ( Direct solution is not used -> ((A^TA)^-1)*(A^T)*y) )
            coeffs, _, _, _ = np.linalg.lstsq(A, np.array(datas_2), rcond=None)
            return coeffs

    @staticmethod
    def FFT(data):
        n = len(data)

        # The DFT of a single point is the point itself.
        if n<=1:
            return data
        
        # Split the signals into even and odd parts
        even = SignalProcessor.FFT(data[0::2])
        odd = SignalProcessor.FFT(data[1::2])

        combined = np.zeros(n, dtype=complex)

        for k in range (n // 2):

            # Calculate the Twiddle Factor: W_N^k = e^(-i * 2 * pi * k / n)
            twiddle = cmath.exp(-2j * cmath.pi * k / n)


            # Apply the Butterfly Operation
            # X[k] = E[k] + W_N^k * O[k]
            combined[k] = even[k] + twiddle * odd[k]
            
            # X[k + n/2] = E[k] - W_N^k * O[k]
            combined[k + n // 2] = even[k] - twiddle * odd[k]

        return combined