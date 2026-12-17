import numpy as np 

def prepare_imgs(reference,processed):
    if processed is None or reference is None:
        raise ValueError("reference and processed images must not be None.")
    proc=np.asarray(processed,dtype=np.float64)            
    ref=np.asarray(reference,dtype=np.float64)
    if ref.size==0 or proc.size==0:
        raise ValueError("images must be not empty")
    if ref.shape != proc.shape:
        raise ValueError(f" images shapes don't match (don't have the same dimentions):{ref.shape} ,{proc.shape}")
    
    return ref,proc

def compute_mse(reference,processed):
    ref, proc = prepare_imgs(reference, processed)
    mse=np.mean((ref-proc)**2)
    return float(mse)
    
def compute_psnr(reference,processed,max_val=255.0):
    if max_val <= 0 :
        raise ValueError("maximum value must more than 0 .")
    mse=compute_mse(reference,processed)
    if mse==0.0:
        return float("inf")#infinity
    else:
        psnr=10.0*np.log10((max_val**2)/mse)
        return float(psnr) 
"""
if __name__ == "__main__":
    img1 = [[100, 150], [200, 50]]
    img2 = [[100, 150], [200, 50]]
    img3 = [[104, 150], [200, 50]]

    print("Identical -> MSE:", compute_mse(img1, img2), "PSNR:", compute_psnr(img1, img2))
    print("Different -> MSE:", compute_mse(img1, img3), "PSNR:", compute_psnr(img1, img3))
"""