from utils.write_data import write_data
from example_params import params_from_yaml

def set_parameters(experiment_name,output_path,listterm,Nx,Ny,Nr,params_file):
  params = params_from_yaml(params_file)
  print(params)
  write_data('test_output',params)


set_parameters(0,0,0,0,0,0,"example_config_const.yaml")
