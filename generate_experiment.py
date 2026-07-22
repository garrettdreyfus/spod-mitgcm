from .utils import writing_tools as wt
from .utils.yaml_tools import evaluate_params, load_yaml, generate_grid, estimate_deltaT
import subprocess
from pathlib import Path
import ipdb


def create_experiment(params_file,funcs):
  params = load_yaml(params_file)
  params = generate_grid(params)
  params = evaluate_params(params)

  subprocess.run(['mkdir',f'{params['system']['out_path']}'])
  subprocess.run(['mkdir',f'{params['system']['out_path']}/build'])
  subprocess.run(['mkdir',f'{params['system']['out_path']}/input'])
  subprocess.run(['mkdir',f'{params['system']['out_path']}/input'])
  subprocess.run(['mkdir',f'{params['system']['out_path']}/code'])

  for f in funcs:
    params = f(params)

  params = estimate_deltaT(params)

  wt.write_data(params)
  wt.write_eedata(params)
  wt.write_pkg(params)
  wt.write_kpp(params)
  wt.write_cal(params)
  wt.write_shelfice(params)
  wt.write_exf(params)
  wt.write_rbcs(params)
  wt.write_mnc(params)
  wt.write_diags(params)
  wt.write_obcs(params)
  wt.write_sizeh(params)
  wt.copy_defaults(params)
  wt.write_run(params)
  wt.write_build_and_run(params)
  wt.upload_to_cluster(params)
  wt.download_from_cluster(params)
  wt.write_run_mitgcm(params)
  wt.build_file(params)



  return params



def estimate_walltime(params):
  ###%%%%%%%%%%%%%%%%%%%%%%%%%%%
  ###%% ESTIMATE WALL TIME %%%%%
  ###%%%%%%%%%%%%%%%%%%%%%%%%%%%

  ### Computation time (in hours) per gridpoint (in space and time) 
  ### assigned to each processor.  
  alpha = 0.63e-9

  ### Estimated total computation time in hours (assumes one tile per
  ### processor). 
  ### This seems to provide a decent estimate when OLx is
  ### comparable to sNx or OLy is comparable to sNy 'ghost' gridpoints
  ### require perhaps half as much processing as 'real' gridpoints.
  comp = params['mitgcm']['comp']
  user = params['user']
  comptime = alpha*(comp['sNx']+comp['OLx'])*(comp['sNy']+comp['OLy'])*comp['Nr']*user['nTimeSteps']
