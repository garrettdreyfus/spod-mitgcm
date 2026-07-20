from .format_param import format_param
import ipdb
import subprocess
import os
###
### write_data
###
### Writes the 'data' input file from the cell array PARM of parmlist 
### objects. 'realfmt' specifies the output formatting for real 
### numbers, and 'listterm' specifies the termination character for fortran
### NAMELISTS.
###
def write_data(data):
    dirname = data['system']['out_path']
    fcontent = ""
    ### Open the 'data' file

    ### Write out file title text
    fcontent += '\r\n'.join([
        '# ====================',
        '# | Model parameters |',
        '# ====================',
    ''])

    ### Parameter section titles
    titles = [
        'Continuous equation parameters', 
        'Elliptic solver parameters', 
        'Time stepping parameters',
        'Gridding parameters', 
        'Input datasets']

    ### For each parameter section 
    parms = ['parm01','parm02','parm03','parm04','parm05']
    for i in range(len(parms)):
        k = parms[i]

        ### Write section header
        fcontent += f"# {titles[i]}\r\n"
        fcontent += f" &PARM0{i+1}\r\n"

        ### Write each parameter out to the 'data' file
        for paramName in data['mitgcm']['core'][k].keys():      
            fcontent += format_param(paramName,data['mitgcm']['core'][k][paramName],)

        ### Write section footer
        fcontent += '&\r\n'
        fcontent += '\r\n'


    ### Close the file when we're finished
    with open(dirname+"/input/data", "w") as f:
        f.write(fcontent)

def write_eedata(data):
    dirname = data['system']['out_path']
    fcontent = "\r\n".join(["# nTx - No. threads per process in X",
     "# nTy - No. threads per process in Y",
     "&EEPARMS",
     f"nTx={data['mitgcm']['comp']['nTx']},",
     f"nTy={data['mitgcm']['comp']['nTy']},",
     "&\r\n"])
    with open(dirname+"/input/eedata", "w") as f:
        f.write(fcontent)

def write_pkg(data):
    dirname = data['system']['out_path']
    ### Write out file title text
    fcontent = '\r\n'.join([
        '# =======================',
    '# | Package parameters |',
    '# =======================',
    ''])


    ### Parameter section titles
    fcontent+= '# Active packages\r\n'
    fcontent+= ' &PACKAGES\r\n'   

    for paramName in data['mitgcm']['pkg'].keys():      
        fcontent += format_param(paramName,data['mitgcm']['pkg'][paramName])

    ### Write section footer
    fcontent+=' &\r\n'
    print(dirname+"/input/data.pkg")
    with open(dirname+"/input/data.pkg", "w") as f:
        f.write(fcontent)

def write_kpp(data):
    dirname = data['system']['out_path']
    ### Write out file title text
    fcontent = '\r\n'.join([
        '# =======================',
    '# | KPP parameters |',
    '# =======================',
    ''])


    ### Parameter section titles
    fcontent+= ' &KPP_PARM01\r\n'   

    for paramName in data['mitgcm']['kpp'].keys():      
        fcontent += format_param(paramName,data['mitgcm']['kpp'][paramName])

    ### Write section footer
    fcontent+=' &\r\n'
    with open(dirname+"/input/data.kpp", "w") as f:
        f.write(fcontent)

def write_cal(data):
    dirname = data['system']['out_path']
    ### Write out file title text
    fcontent = '\r\n'.join([
        '# =======================',
    '# | Calendar parameters |',
    '# =======================',
    ''])


    ### Parameter section titles
    fcontent+= ' &CAL_NML\r\n'   

    for paramName in data['mitgcm']['cal'].keys():      
        fcontent += format_param(paramName,data['mitgcm']['cal'][paramName])

    ### Write section footer
    fcontent+=' &\r\n'
    with open(dirname+"/input/data.cal", "w") as f:
        f.write(fcontent)

def write_shelfice(data):
    dirname = data['system']['out_path']
    ### Write out file title text
    fcontent = '\r\n'.join([
        '# =======================',
    '# | SHELFICE parameters|',
    '# =======================',
    ''])


    ### Parameter section titles
    fcontent+= ' &SHELFICE_PARM01\r\n'   

    for paramName in data['mitgcm']['shelfice'].keys():      
        fcontent += format_param(paramName,data['mitgcm']['shelfice'][paramName])

    ### Write section footer
    fcontent+=' &\r\n'
    with open(dirname+"/input/data.shelfice", "w") as f:
        f.write(fcontent)

def write_exf(data):
    dirname = data['system']['out_path']
    fcontent = ""
    ### Open the 'data' file

    ### Write out file title text
    fcontent += '\r\n'.join([
        '# ====================',
        '# | EXF parameters |',
        '# ====================',
    ''])

    ### For each parameter section 
    parms = ['parm01','parm02','parm03','parm04','parm05']
    for i in range(len(parms)):
        k = parms[i]

        ### Write section header
        fcontent += f" &EXF_NML_0{i+1}\r\n"

        ### Write each parameter out to the 'data' file
        if k in data['mitgcm']['exf'].keys():
            for paramName in data['mitgcm']['exf'][k].keys():      
                fcontent += format_param(paramName,data['mitgcm']['exf'][k][paramName],)

        ### Write section footer
        fcontent += '&\r\n'
        fcontent += '\r\n'


    ### Close the file when we're finished
    with open(dirname+"/input/data.exf", "w") as f:
        f.write(fcontent)

def write_rbcs(data):
    dirname = data['system']['out_path']
    fcontent = ""
    ### Open the 'data' file

    ### Write out file title text
    fcontent += '\r\n'.join([
        '# ====================',
        '# | RBCS parameters |',
        '# ====================',
    ''])

    ### For each parameter section 
    parms = ['parm01','parm02','parm03','parm04','parm05']
    for i in range(len(parms)):
        k = parms[i]

        ### Write section header
        fcontent += f" &RBCS_PARM0{i+1}\r\n"

        ### Write each parameter out to the 'data' file
        if k in data['mitgcm']['rbcs'].keys():
            for paramName in data['mitgcm']['rbcs'][k].keys():      
                fcontent += format_param(paramName,data['mitgcm']['rbcs'][k][paramName],)

        ### Write section footer
        fcontent += '&\r\n'
        fcontent += '\r\n'

    ### Close the file when we're finished
    with open(dirname+"/input/data.rbcs", "w") as f:
        f.write(fcontent)

def write_diags(data):
    dirname = data['system']['out_path']
    fcontent = ""
    ### Open the 'data' file

    ### Write out file title text
    fcontent += '\r\n'.join([
        '# ==========================',
        '# | DIAGNOSTICS parameters |',
        '# ==========================',
    ''])

    ### For each parameter section 
    diag_names = list(sorted(list(data['mitgcm']['diag'].keys())))
    fcontent += f" &DIAGNOSTICS_LIST\r\n"
    for k in diag_names:
        if 'value' in data['mitgcm']['diag'][k].keys():
            fcontent += format_param(k,data['mitgcm']['diag'][k],)
    counter = 1
    for k in diag_names:
        if 'freq' in data['mitgcm']['diag'][k].keys():
            fcontent += f"fields(1,{counter})='{k}',\r\n"
            fcontent += f"fileName({counter})='{k}',\r\n"
            fcontent += f"frequency({counter})={data['mitgcm']['diag'][k]['freq']:.8e},\r\n"
            fcontent += f"timePhase({counter})=0.00000000e+00,\r\n"
            counter += 1
        if 'inst' in data['mitgcm']['diag'][k].keys():
            fcontent += f"fields(1,{counter})='{k}',\r\n"
            fcontent += f"fileName({counter})='{k}_inst',\r\n"
            fcontent += f"frequency({counter})=-{data['mitgcm']['diag'][k]['freq']:.8e},\r\n"
            fcontent += f"timePhase({counter})=0.00000000e+00,\r\n"
            counter += 1
    fcontent += "# Statistics package choices\r\n"
    fcontent += "&DIAG_STATIS_PARMS\r\n"
    fcontent += "&\r\n"

    ### Close the file when we're finished
    with open(dirname+"/input/data.diagnostics", "w") as f:
        f.write(fcontent)

def write_obcs(data):
    dirname = data['system']['out_path']
    fcontent = ""
    ### Open the 'data' file

    ### Write out file title text
    fcontent += '\r\n'.join([
        '# ====================',
        '# | OBCS parameters |',
        '# ====================',
    ''])
    fcontent += "# Open boundary types and locations\r\n"

    ### For each parameter section 
    parms = ['parm01','parm02','parm03']
    for i in range(len(parms)):
        k = parms[i]

        ### Write section header
        fcontent += f" &OBCS_PARM0{i+1}\r\n"

        ### Write each parameter out to the 'data' file
        if k in data['mitgcm']['obcs'].keys():
            for paramName in data['mitgcm']['obcs'][k].keys():      
                fcontent += format_param(paramName,data['mitgcm']['obcs'][k][paramName],)

        ### Write section footer
        fcontent += '&\r\n'
        fcontent += '\r\n'

    ### Close the file when we're finished
    with open(dirname+"/input/data.obcs", "w") as f:
        f.write(fcontent)

def copy_defaults(params):
  out_path = params['system']['out_path']
  package_dir = os.path.dirname(os.path.abspath(__file__))
  subprocess.run(["cp", "-R", f"{package_dir}/../DEFAULTS/code",f"{out_path}/code"])
  resultslist = './DEFAULTS/results/'
  subprocess.run(['cp', '-R',f"{package_dir}/../DEFAULTS/results/", f'{out_path}/results'])

def write_sizeh(params):
  output_dir = params['system']['out_path']
  fcontent = f"""CBOP  
  C    !ROUTINE: SIZE.h  
  C    !INTERFACE:  
  C    include SIZE.h  
  C    !DESCRIPTION: \\bv  
  C     *==========================================================*  
  C     | SIZE.h Declare size of underlying computational grid.       
  C     *==========================================================*  
  C     | The design here support a three-dimensional model grid      
  C     | with indices I,J and K. The three-dimensional domain        
  C     | is comprised of nPx*nSx blocks of size sNx along one axis   
  C     | nPy*nSy blocks of size sNy along another axis and one       
  C     | block of size Nz along the final axis.                      
  C     | Blocks have overlap regions of size OLx and OLy along the   
  C     | dimensions that are subdivided.                             
  C     *==========================================================*  
  C     \\ev  
  CEOP  
  C     Voodoo numbers controlling data layout.  
  C     sNx :: No. X points in sub-grid.  
  C     sNy :: No. Y points in sub-grid.  
  C     OLx :: Overlap extent in X.  
  C     OLy :: Overlat extent in Y.  
  C     nSx :: No. sub-grids in X.  
  C     nSy :: No. sub-grids in Y.  
  C     nPx :: No. of processes to use in X.  
  C     nPy :: No. of processes to use in Y.  
  C     Nx  :: No. points in X for the total domain.  
  C     Ny  :: No. points in Y for the total domain.  
  C     Nr  :: No. points in Z for full process domain.  
        INTEGER sNx  
        INTEGER sNy  
        INTEGER OLx  
        INTEGER OLy  
        INTEGER nSx  
        INTEGER nSy  
        INTEGER nPx  
        INTEGER nPy  
        INTEGER Nx  
        INTEGER Ny  
        INTEGER Nr  
        PARAMETER (  
       &           sNx =  {params['mitgcm']['comp']['sNx']}  
       &           sNy =  {params['mitgcm']['comp']['sNy']}  
       &           OLx =  {params['mitgcm']['comp']['OLx']}  
       &           OLy =  {params['mitgcm']['comp']['OLy']}  
       &           nSx =  {params['mitgcm']['comp']['nSx']}  
       &           nSy =  {params['mitgcm']['comp']['nSy']}  
       &           nPx =  {params['mitgcm']['comp']['nPx']}  
       &           nPy =  {params['mitgcm']['comp']['nPy']}  
       &           Nx  =  {params['mitgcm']['comp']['Nx']}
       &           Ny  =  {params['mitgcm']['comp']['Ny']}
       &           Nr  =  {params['mitgcm']['comp']['Nr']}  
    
  C     MAX_OLX :: Set to the maximum overlap region size of any array  
  C     MAX_OLY    that will be exchanged. Controls the sizing of exch  
  C                routine buffers.  
        INTEGER MAX_OLX  
        INTEGER MAX_OLY  
        PARAMETER ( MAX_OLX = OLx,  
       &            MAX_OLY = OLy )
 """
  with open(output_dir+"/code/SIZE.h", "w") as f:
    f.write(fcontent)



def write_run(params):
  out_path = params['system']['out_path']
  fcontent = """
  ln -s ../input/* ./ 
  ln -s ../build/mitgcmuv 
  qsub run_mitgcm > output.txt
  """

  ### Close the file when we're finished
  with open(out_path+"/results/run.sh", "w") as f:
      f.write(fcontent)



###%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
###%% CREATE SHELL FILE FOR COMPILING AND RUNNING MITGCM %%%%%
###%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

### A file to build and run MITgcm, for user convenience if they're
### confident that everything is set up correctly

def write_build_and_run(params):
### Commands to link input and build folders to results folder
  out_path = params['system']['out_path']
  fcontent = """
  cd ./{out_path}/build/
  sh build.sh
  cd ../{out_path}/results
  sh run.sh
  """
  with open(out_path+"/build_and_run.sh", "w") as f:
      f.write(fcontent)


###%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
###%% CREATE SHELL FILES FOR UPLOADING AND DOWNLOADING %%%%%
###%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%


def upload_to_cluster(params):
  ### Upload command
  system = params['system']
  fcontent = f"rsync -av --update '../',{system['exp_name']} {system['username']}@{system['clustername']}:{system['clusterdir']}"
  with open(params['system']['out_path']+"/upload_to_cluster.sh", "w") as f:
      f.write(fcontent)


### Download command
def download_from_cluster(params):
  system = params['system']
  serverpath = system['clusterdir'] + system['exp_name']
  fcontent = f"rsync -av --update {system['username']}@{system['clustername']}:{serverpath}/* ./results/"
  with open(params['system']['out_path']+"/download_from_cluster.sh", "w") as f:
      f.write(fcontent)

def build_file(params):
  ### Build commands - depend on whether MPI is used
  output_dir = params['system']['out_path']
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
