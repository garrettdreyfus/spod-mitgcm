from .utils import writing_tools as wt
from .utils.yaml_tools import evaluate_params, load_yaml, generate_grid, estimate_deltaT
import subprocess
from pathlib import Path
import ipdb
import numpy as np
import matplotlib.pyplot as plt
import cmocean.cm as cm
from matplotlib.colors import ListedColormap


import yaml


def create_experiment(params_file,funcs,code_file = None):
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
  wt.write_diagnostics_size(params)
  wt.copy_defaults(params)
  wt.write_run(params)
  wt.write_build_and_run(params)
  wt.upload_to_cluster(params)
  wt.download_from_cluster(params)
  wt.write_run_mitgcm(params)
  wt.build_file(params)

  subprocess.run(['cp',params_file,f'{params['system']['out_path']}'])

  if code_file:
    subprocess.run(['cp',code_file,f'{params['system']['out_path']}'])
    
  summary_figures(params)

  return params

def summary_figures(params):
  bathfname = params['mitgcm']['core']['parm05']['bathyFile']['value']
  sifname = params['mitgcm']['shelfice']['SHELFICEtopoFile']['value']
  sffname = params['mitgcm']['core']['parm05']['saltFluxFile']['value']
  mwfname = params['mitgcm']['core']['parm05']['meridWindFile']['value']
  zwfname = params['mitgcm']['core']['parm05']['zonalWindFile']['value']
  surfqnetfname = params['mitgcm']['core']['parm05']['surfQnetFile']['value']
  obntfname = params['mitgcm']['obcs']['parm01']['OBNtFile']['value']
  obnsfname = params['mitgcm']['obcs']['parm01']['OBNsFile']['value']

  Nx,Ny,Nr = params['mitgcm']['comp']['Nx'],params['mitgcm']['comp']['Ny'], params['mitgcm']['comp']['Nr']
  Lx,Ly = params['user']['Lx'],params['user']['Ly']
  yy = np.linspace(0,Ly,Ny)
  xx = np.linspace(0,Lx,Nx)


  subprocess.run(['mkdir',f'{params['system']['out_path']}/input-pics'])
  if bathfname:
    h = np.fromfile(f'{params['system']['out_path']}/input/{bathfname}', '>f8').reshape(Ny, Nx)
    plt.pcolormesh(xx/1000,yy/1000,h,cmap=cm.deep)
    plt.xlabel("X (km)")
    plt.ylabel("Y (km)")
    plt.title("Bathymetric Depth (m)")
    plt.colorbar()
    plt.savefig(f'{params['system']['out_path']}/input-pics/bath.png')
    plt.close()
  if sifname:
    h = np.fromfile(f'{params['system']['out_path']}/input/{sifname}', '>f8').reshape(Ny, Nx)
    h[h==0] = np.nan
    plt.pcolormesh(xx/1000,yy/1000,h,cmap=cm.deep)
    plt.xlabel("X (km)")
    plt.ylabel("Y (km)")
    plt.title("Ice shelf depth")
    plt.colorbar()
    plt.savefig(f'{params['system']['out_path']}/input-pics/shelfice.png')
    plt.close()
  if sffname:
    sf = np.fromfile(f'{params['system']['out_path']}/input/{sffname}', '>f8').reshape(Ny, Nx)
    sf[sf==0] = np.nan
    im = plt.pcolormesh(xx/1000,yy/1000,sf,cmap=cm.matter)

    h = np.fromfile(f'{params['system']['out_path']}/input/{bathfname}', '>f8').reshape(Ny, Nx)
    h[h!=0] = np.nan
    cmap = ListedColormap(['black', 'black']) 
    plt.pcolormesh(xx/1000,yy/1000,h,cmap=cmap)

    si = np.fromfile(f'{params['system']['out_path']}/input/{sifname}', '>f8').reshape(Ny, Nx)
    si[si==0] = np.nan
    cmap = ListedColormap(['cyan', 'cyan']) 
    plt.pcolormesh(xx/1000,yy/1000,si,cmap=cmap)

    plt.xlabel("X (km)")
    plt.ylabel("Y (km)")
    plt.title("Imposed salt flux (((g/kg).kg/m2/s))")
    plt.colorbar(im)
    plt.savefig(f'{params['system']['out_path']}/input-pics/saltflux.png')
    plt.close()
     
  if mwfname:
    mw = np.fromfile(f'{params['system']['out_path']}/input/{mwfname}', '>f8').reshape(Ny, Nx)
    im = plt.pcolormesh(xx/1000,yy/1000,mw,cmap=cm.curl)
    h = np.fromfile(f'{params['system']['out_path']}/input/{bathfname}', '>f8').reshape(Ny, Nx)

    h = np.fromfile(f'{params['system']['out_path']}/input/{bathfname}', '>f8').reshape(Ny, Nx)
    h[h!=0] = np.nan
    cmap = ListedColormap(['black', 'black']) 
    plt.pcolormesh(xx/1000,yy/1000,h,cmap=cmap)

    si = np.fromfile(f'{params['system']['out_path']}/input/{sifname}', '>f8').reshape(Ny, Nx)
    si[si==0] = np.nan
    cmap = ListedColormap(['cyan', 'cyan']) 
    plt.pcolormesh(xx/1000,yy/1000,si,cmap=cmap)


    plt.xlabel("X (km)")
    plt.ylabel("Y (km)")
    plt.title("Meridional Wind Stress (N/m2)")
    plt.colorbar(im)
    plt.savefig(f'{params['system']['out_path']}/input-pics/meridwindstress.png')
    plt.close()

  if zwfname:
    zw = np.fromfile(f'{params['system']['out_path']}/input/{zwfname}', '>f8').reshape(Ny, Nx)
    im = plt.pcolormesh(xx/1000,yy/1000,zw,cmap=cm.curl,zorder=0)

    h = np.fromfile(f'{params['system']['out_path']}/input/{bathfname}', '>f8').reshape(Ny, Nx)
    h[h!=0] = np.nan
    cmap = ListedColormap(['black', 'black']) 
    plt.pcolormesh(xx/1000,yy/1000,h,cmap=cmap,zorder=1)

    si = np.fromfile(f'{params['system']['out_path']}/input/{sifname}', '>f8').reshape(Ny, Nx)
    si[si==0] = np.nan
    cmap = ListedColormap(['cyan', 'cyan']) 
    plt.pcolormesh(xx/1000,yy/1000,si,cmap=cmap,zorder=1)

    plt.xlabel("X (km)")
    plt.ylabel("Y (km)")
    plt.title("Zonal Wind Stress (N/m2)")
    plt.colorbar(im)
    plt.savefig(f'{params['system']['out_path']}/input-pics/zonalwindstress.png')

    plt.close()
     
  if surfqnetfname:
    zw = np.fromfile(f'{params['system']['out_path']}/input/{surfqnetfname}', '>f8').reshape(Ny, Nx)
    im = plt.pcolormesh(xx/1000,yy/1000,zw,cmap=cm.balance,zorder=0)

    h = np.fromfile(f'{params['system']['out_path']}/input/{bathfname}', '>f8').reshape(Ny, Nx)
    h[h!=0] = np.nan
    cmap = ListedColormap(['black', 'black']) 
    plt.pcolormesh(xx/1000,yy/1000,h,cmap=cmap,zorder=1)

    si = np.fromfile(f'{params['system']['out_path']}/input/{sifname}', '>f8').reshape(Ny, Nx)
    si[si==0] = np.nan
    cmap = ListedColormap(['cyan', 'cyan']) 
    plt.pcolormesh(xx/1000,yy/1000,si,cmap=cmap,zorder=1)

    plt.xlabel("X (km)")
    plt.ylabel("Y (km)")
    plt.title("Surf Qnet (W/m2)")
    plt.colorbar(im)
    plt.savefig(f'{params['system']['out_path']}/input-pics/surfqnet.png')
    plt.close()

  if obntfname and obnsfname:

    obnt = np.fromfile(f'{params['system']['out_path']}/input/{obntfname}', '>f8').reshape(Nr, Nx)
    obns = np.fromfile(f'{params['system']['out_path']}/input/{obnsfname}', '>f8').reshape(Nr, Nx)

    fig, (ax1, ax2) = plt.subplots(1,2,figsize(20,10))
    im = ax1.pcolormesh(xx/1000,params['user']['zz'],obnt,cmap=cm.thermal,zorder=0)
    plt.colorbar(im,ax=ax1)
    ax1.set_xlabel("X (km)")
    ax1.set_ylabel("Depth (m)")
    ax1.set_title("Northern open boundary temperature")

    im = ax2.pcolormesh(xx/1000,params['user']['zz'],obns,cmap=cm.haline,zorder=0)
    ax2.set_xlabel("X (km)")
    ax2.set_ylabel("Depth (m)")
    ax2.set_title("Northern open boundary salinity")
    plt.colorbar(im,ax=ax2)

    plt.savefig(f'{params['system']['out_path']}/input-pics/obnst.png')
    plt.close()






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
