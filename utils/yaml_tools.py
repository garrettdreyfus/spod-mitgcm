from .constants import *
import yaml
import ipdb
import numpy as np
from scipy.interpolate import CubicSpline
from tqdm import tqdm 
from densmdjwf import densmdjwf

def load_yaml(fname):
    with open(fname, "r") as file:
        # safe_load converts YAML into native Python dicts and lists
        data = yaml.safe_load(file)
    data['gen'] = {}
    return data

def generate_vertical_grid(data):
    ### Variable grid with high resolution at ice shelf cavity depths, very high in surface mixed layer    
    dz0 = 2
    dz1 = 15 
    dz2 = 20
    dz3 = 100
    dz4 = 200  
    N0 = 1
    N1 = 20 
    N2 = 50
    N3 = 15
    N4 = 5  
    nn_c = np.cumsum([N0,N1,N2,N3,N4])
    dz_c = [dz0,dz1,dz2,dz3,dz4]
    nn = range(N1+N2+N3+N4+1)
    cs = CubicSpline(nn_c, dz_c)
    dz = cs(nn)

    zz = -np.cumsum((dz+np.concatenate(([0],dz[0:-1])))/2)
    if len(zz) != data['mitgcm']['comp']['Nr']:
        print("NR IS NOT RIGHT LENGTH")
        exit()
    data['user']['zz'] = zz
    data['user']['dz'] = dz
    data['mitgcm']['core']['parm04']['delR'] = {'value':dz,'type':types["PARM_REALS"]} 

    return data


 
def estimate_deltaT(params):
    # stolen from Andrew L. Stewarts matlab code
  ######%%%%%%%%%%%%%%%%%%%%%%%%%
  ##### CALCULATE TIME STEP #%%%%
  ######%%%%%%%%%%%%%%%%%%%%%%%%%     

  ### These estimates are in no way complete, but they give at least some
  ### idea of the time step needed to keep things stable. In complicated 
  ### simulations, preliminary tests may be required to estimate the
  ### parameters used to calculate these time steps.        
  
  ### Gravity wave CFL
  ### Check Brunt-Vaisala frequency using model EOS    

  tempfname = params['mitgcm']['core']['parm05']['hydrogThetaFile']['value']
  saltfname = params['mitgcm']['core']['parm05']['hydrogSaltFile']['value']
  bathfname = params['mitgcm']['core']['parm05']['bathyFile']['value']

  Nx,Ny,Nr = params['mitgcm']['comp']['Nx'],params['mitgcm']['comp']['Ny'], params['mitgcm']['comp']['Nr']
  Ly = params['user']['Ly']

  y = np.linspace(0,Ly,Ny)

  T = np.fromfile(params['system']['out_path']+"/input/"+tempfname, dtype='>f8').reshape((Nr,Ny, Nx))
  S = np.fromfile(params['system']['out_path']+"/input/"+saltfname, dtype='>f8').reshape((Nr,Ny, Nx))
  h = np.fromfile(params['system']['out_path']+"/input/"+bathfname, dtype='>f8').reshape((Ny, Nx))

  zz = params['user']['zz']
  dx = params['user']['Lx']/params['mitgcm']['comp']['Nx']  
  dy = params['user']['Ly']/params['mitgcm']['comp']['Ny']  
  rhoConst = params['mitgcm']['core']['parm01']['rhoConst']['value']
  g = params['mitgcm']['core']['parm01']['gravity']['value']
  beta = params['mitgcm']['core']['parm01']['beta']['value']
  f0 = params['mitgcm']['core']['parm01']['f0']['value']
  viscAh = params['mitgcm']['core']['parm01']['viscAh']['value']
  viscAr = params['mitgcm']['core']['parm01']['viscAr']['value']
  viscA4 = params['mitgcm']['core']['parm01']['viscA4']['value']
  diffKhT = params['mitgcm']['core']['parm01']['diffKhT']['value']
  diffKrT = params['mitgcm']['core']['parm01']['diffKhT']['value']

  Pa1dbar = 1e4

  pp = -rhoConst*g*zz/Pa1dbar ### Crude pressure estimate
  N2 = np.zeros((Nr-1,Ny,Nx))
  pp_mid = 0.5*(pp[-1]+pp[1:])
  for k in range(len(N2)):
    N2[k] = -(g/rhoConst)*(densmdjwf(S[k],T[k],pp_mid[k]) - densmdjwf(S[k+1],T[k+1],pp_mid[k])) / (zz[k]-zz[k+1])
  
  ### Calculate internal wave speed and first Rossby radius of deformation
  dzData = zz[:-1]-zz[1:]
  N = np.sqrt(N2)
  Cig = np.zeros(h.shape)
  print("calculating N2")

  for k in tqdm(range(len(dzData))):
      mask = zz[k] > h
      lowerbound = zz[k]-h
      lowerbound[lowerbound<dzData[k]] = dzData[k]
      Cig[mask] = Cig[mask] + N2[k][mask]*lowerbound[mask]



  ### N.B. this is actually wrong - the wave speed should be NH/pi, whereas 
  ### here we define it as NH. Doing this results in a smaller time step,
  ### which actually seems to be closer to the stability threshold for
  ### some reason.
  # Rd = Cig/(pi*abs(f0+beta*y)) 
 


  ### Upper bound for absolute horizontal fluid velocity (m/s)
  ### At the moment this is just an estimate
  Umax = 2
  ### Max gravity wave speed
  cmax = np.max(Cig)
  ### Max gravity wave speed using total ocean depth
  cgmax = Umax + cmax
  ### Advective CFL
  deltaT_adv = min([0.25*dx/cmax,0.25*dy/cmax])
  ### Gravity wave CFL
  deltaT_gw = min([0.25*dx/Umax,0.25*dy/Umax])
  ### CFL time step based on full gravity wave speed
  deltaT_fgw = min([0.25*dx/cgmax,0.25*dy/cgmax])
    
  ### Other stability conditions
  
  ### Inertial CFL time step (Sf0<=0.5)
  deltaT_itl = 0.5/abs(f0)
  ### Time step constraint based on horizontal diffusion 
  if viscAh != 0:
      deltaT_Ah = float(0.5*min((dx,dy))**2)/(4*viscAh)
  else:
      deltaT_Ah = np.nan
  ### Time step constraint based on vertical diffusion
  if viscAr != 0:
      print(viscAr)
      deltaT_Ar = 0.5*np.min(dzData)**2 / (4*viscAr)
  else:
      deltaT_Ar = np.nan
  ### Time step constraint based on biharmonic viscosity 
  if viscA4 != 0:
    deltaT_A4 = 0.5*min((dx,dy))**4/(32*viscA4)
  else:
    deltaT_A4 = np.nan
  ### Time step constraint based on horizontal diffusion of temp 
  if diffKhT !=0:
    deltaT_KhT = 0.4*min((dx,dy))**2/(4*diffKhT)    
  else:
    deltaT_KhT = np.nan
  ### Time step constraint based on vertical diffusion of temp 
  if diffKrT !=0:
    deltaT_KrT = 0.4*min(dzData)**2 / (4*diffKrT)
  else:
    deltaT_KrT = np.nan
  ### Time step size  
  deltaT = np.nanmin([deltaT_fgw,deltaT_gw,deltaT_adv,deltaT_itl,deltaT_Ah,deltaT_Ar,deltaT_KhT,deltaT_KrT,deltaT_A4]);
  deltaT = round(deltaT)

  nTimeSteps = np.ceil(params['user']['simTime']/deltaT)
  simTimeAct = nTimeSteps*deltaT


  params['mitgcm']['core']['parm03']['deltaT'] = {"value": deltaT, "type":2} 
  params['mitgcm']['core']['parm03']['endTime'] = {"value": simTimeAct, "type":2} 

  return params


def generate_grid(data):
    comp = data['mitgcm']['comp']

    out={}
    for k in data['user']:
        exec(f"out={data['user'][k]}",units,out)
        data['user'][k] = out['out']

    data['mitgcm']['comp']['Nx'] = comp['sNx']*comp['nSx']*comp['nPx']
    data['mitgcm']['comp']['Ny'] = comp['sNy']*comp['nSy']*comp['nPy']
    data['mitgcm']['comp']['nodes'] = comp['nPx']*comp['nPy']

    ### Zonal grid
    dx = data['user']['Lx']/data['mitgcm']['comp']['Nx']  
    xx = np.asarray(range(data['mitgcm']['comp']['Nx']))*dx

    ### Uniform meridional grid   
    dy = (data['user']['Ly']/data['mitgcm']['comp']['Ny'])*np.ones(data['mitgcm']['comp']['Ny'])
    yy = np.cumsum((dy + np.concatenate(([0],dy[0:-1])))/2)

    data['gen']['xx'] = xx
    data['gen']['yy'] = yy

    data['mitgcm']['core']['parm04']['delX'] = {'value':dx**np.ones(data['mitgcm']['comp']['Nx']),'type':types["PARM_REALS"]} 
    data['mitgcm']['core']['parm04']['delY'] = {'value':dy,'type':types["PARM_REALS"]} 
    data = generate_vertical_grid(data)
    return data


def evaluate_params(data):
    ## Set biharmonic diffusivities as a fraction of the maximum stable
    ### grid-scale hyperdiffusion
    # diffK4Tgrid = 0;   ##### Update: 20210627
    # diffK4Sgrid = 0;   ##### Update: 20210627
    # diffK4T = diffK4Tgrid * max([dx,dy])^4 / (32*deltaT);
    # diffK4S = diffK4Sgrid * max([dx,dy])^4 / (32*deltaT);
    # data['mitgcm']['parm01']['diffK4T']=[diffK4T,PARM_REAL]; 
    # data['mitgcm']['parm01']['diffK4S']=[diffK4S,PARM_REAL];
    # data['mitgcm']['parm01']['hFacMinDr']=[min(dz),PARM_REAL];  
    out={}
    for k in data['user']:
        if type(data['user'][k]) == str:
            exec(f"out={data['user'][k]}",units,out)
    for upperlevel in data['mitgcm'].keys():
        if 'parm' in list(data['mitgcm'][upperlevel].keys())[0]:
            for parm in data['mitgcm'][upperlevel].keys(): 
                for f in data['mitgcm'][upperlevel][parm].keys():
                    if 'eval' in data['mitgcm'][upperlevel][parm][f].keys() and data['mitgcm'][upperlevel][parm][f]['eval']:
                        out={}
                        exec('out = ' + str(data['mitgcm'][upperlevel][parm][f]['value']),(units | globals()) | locals(),out)
                        data['mitgcm'][upperlevel][parm][f]['value'] = out['out']

                    else:
                        data['mitgcm'][upperlevel][parm][f]['value'] = data['mitgcm'][upperlevel][parm][f]['value']

                    out={}
                    exec(f"out = int(  {data['mitgcm'][upperlevel][parm][f]['type']}  )",types,out)
                    data['mitgcm'][upperlevel][parm][f]['type'] = out['out']
        elif upperlevel != 'comp':
            for f in data['mitgcm'][upperlevel].keys():
                if 'eval' in data['mitgcm'][upperlevel][f].keys() and data['mitgcm'][upperlevel][f]['eval']:
                    out={}
                    if 'value' in data['mitgcm'][upperlevel][f].keys():
                        exec('out = ' + data['mitgcm'][upperlevel][f]['value'],units,out)
                        data['mitgcm'][upperlevel][f]['value'] = out['out']
                    if 'freq' in data['mitgcm'][upperlevel][f].keys():
                        exec('out = ' + data['mitgcm'][upperlevel][f]['freq'],units,out)
                        data['mitgcm'][upperlevel][f]['freq'] = out['out']

                else:
                    data['mitgcm'][upperlevel][f]['value'] = data['mitgcm'][upperlevel][f]['value']

                out={}
                exec(f"out = int(  {data['mitgcm'][upperlevel][f]['type']}  )",types,out)
                data['mitgcm'][upperlevel][f]['type'] = out['out']
 
    if data['mitgcm']['pkg']['useSEAICE']:
        # This flag makes to model do a  separate (Eulerian?) time step 
        # for the tendencies due to surface forcing. This is sometime 
        # favorable for stability reasons (and some package such as 
        # seaice work only with this).
        data['mitgcm']['core']['parm03']['forcing_In_AB'] = {'value':False,'type':types["PARM_BOOL"]} 

    return data

### Specifies shape of coastal walls. Must be 1 at x=0 and 0 at x=1
def coastShape(x):
    return 0.5*(1+cos(pi*x))
