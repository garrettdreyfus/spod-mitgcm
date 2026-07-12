from utils.constants import *
import yaml
import ipdb
import numpy as np
from scipy.interpolate import CubicSpline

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
    
    data['mitgcm']['core']['parm04']['delR'] = {'value':dz,'type':types["PARM_REALS"]} 

    return data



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
        exec(f"out={data['user'][k]}",units,out)
    for upperlevel in data['mitgcm'].keys():
        if 'parm' in list(data['mitgcm'][upperlevel].keys())[0]:
            for parm in data['mitgcm'][upperlevel].keys(): 
                for f in data['mitgcm'][upperlevel][parm].keys():
                    if 'eval' in data['mitgcm'][upperlevel][parm][f].keys() and data['mitgcm'][upperlevel][parm][f]['eval']:
                        out={}
                        exec('out = ' + data['mitgcm'][upperlevel][parm][f]['value'],(units | globals()) | locals(),out)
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
