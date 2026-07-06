from utils.constants import *
import yaml
import ipdb

def params_from_yaml(fname):
    mitgcm = {}

    with open(fname, "r") as file:
        # safe_load converts YAML into native Python dicts and lists
        data = yaml.safe_load(file)

    ## Set biharmonic diffusivities as a fraction of the maximum stable
    ### grid-scale hyperdiffusion
    # diffK4Tgrid = 0;   ##### Update: 20210627
    # diffK4Sgrid = 0;   ##### Update: 20210627
    # diffK4T = diffK4Tgrid * max([dx,dy])^4 / (32*deltaT);
    # diffK4S = diffK4Sgrid * max([dx,dy])^4 / (32*deltaT);
    # data['mitgcm']['parm01']['diffK4T']=[diffK4T,PARM_REAL]; 
    # data['mitgcm']['parm01']['diffK4S']=[diffK4S,PARM_REAL];
    # data['mitgcm']['parm01']['hFacMinDr']=[min(dz),PARM_REAL];  
    for k in data['user']:
        exec(f"{k}={data['user'][k]}",globals(),units)
    print(units)
    print("______")
    for parm in data['mitgcm'].keys():
        for f in data['mitgcm'][parm].keys():
            if 'eval' in data['mitgcm'][parm][f].keys() and data['mitgcm'][parm][f]['eval']:
                print(data['mitgcm'][parm][f]['value'])
                out={}
                exec('out = ' + data['mitgcm'][parm][f]['value'],units,out)
                data['mitgcm'][parm][f]['value'] = out['out']

            else:
                data['mitgcm'][parm][f]['value'] = data['mitgcm'][parm][f]['value']

            out={}
            exec(f"out = int(  {data['mitgcm'][parm][f]['type']}  )",types,out)
            data['mitgcm'][parm][f]['type'] = out['out']
    print(data)

    if data['user']['useSeaIce']:
        # This flag makes to model do a  separate (Eulerian?) time step 
        # for the tendencies due to surface forcing. This is sometime 
        # favorable for stability reasons (and some package such as 
        # seaice work only with this).
        data['mitgcm']['parm03']['forcing_In_AB'] = {'value':false,'type':PARM_BOOL} 
    return data

### Specifies shape of coastal walls. Must be 1 at x=0 and 0 at x=1
def coastShape(x):
    return 0.5*(1+cos(pi*x))
