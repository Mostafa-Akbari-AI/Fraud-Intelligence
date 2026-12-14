import numpy as np
from scipy.special import expit
from evaluation import probabilities
from context import ROOT,read,sha

def apply_calibration(p,settings):
 p=probabilities(p);method=settings['method']
 if method=='identity':out=p.copy()
 elif method=='platt':out=expit(settings['coefficient']*np.log(np.clip(p,1e-12,1-1e-12)/(1-np.clip(p,1e-12,1-1e-12)))+settings['intercept'])
 elif method=='isotonic':out=np.interp(p,settings['x'],settings['y'])
 else:raise ValueError('Unknown calibration method')
 return probabilities(out)
def calibrate(p):return apply_calibration(p,read('calibrator.json'))
