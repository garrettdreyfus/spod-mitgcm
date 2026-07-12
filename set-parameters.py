from utils import writing_tools as wt
from example_params import evaluate_params, load_yaml, generate_grid
import subprocess
from pathlib import Path


def set_parameters(experiment_name,output_path,listterm,Nx,Ny,Nr,params_file):
  params = load_yaml(params_file)
  params = generate_grid(params)
  params = evaluate_params(params)
  wt.write_data('test-output',params)
  wt.write_eedata('test-output',params)
  wt.write_pkg('test-output',params)
  wt.write_kpp('test-output',params)
  wt.write_cal('test-output',params)
  wt.write_shelfice('test-output',params)
  wt.write_exf('test-output',params)
  wt.write_rbcs('test-output',params)
  wt.write_diags('test-output',params)
  wt.write_obcs('test-output',params)
  wt.write_sizeh('test-output',params)
  return params

def build_file(output_dir,params):
  ### Build commands - depend on whether MPI is used
  if params['system']['use_mpi']:
    mpistr = '-mpi '
  else: 
    mpistr = ''

  fcontent =  f"""   
  rm my_opt_file
  ln -s {params['system']['toolsdir']}build_options/{params['system']['opt_file']} my_opt_file
  {params['system']['toolsdir']}genmake2 mpistr -mods=../code -of=my_opt_file -rootdir={params['system']['mitgcmdir']}
  make depend
  make --always-make -j 2
  """

  with open(output_dir+"/build/build.sh", "w") as f:
    f.write(fcontent)


subprocess.run(['mkdir','test-output/build'])
subprocess.run(['mkdir','test-output/input'])
subprocess.run(['mkdir','test-output/code'])

wt.copy_defaults('test-output')
params = set_parameters(0,0,0,0,0,0,"example-config/config.yaml")
build_file('test-output',params)
