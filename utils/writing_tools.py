from utils.format_param import format_param
import ipdb
import subprocess
###
### write_data
###
### Writes the 'data' input file from the cell array PARM of parmlist 
### objects. 'realfmt' specifies the output formatting for real 
### numbers, and 'listterm' specifies the termination character for fortran
### NAMELISTS.
###
def write_data(dirname,data):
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

def write_eedata(dirname,data):
    fcontent = "\r\n".join(["# nTx - No. threads per process in X",
     "# nTy - No. threads per process in Y",
     "&EEPARMS",
     f"nTx={data['mitgcm']['comp']['nTx']},",
     f"nTy={data['mitgcm']['comp']['nTy']},",
     "&\r\n"])
    with open(dirname+"/input/eedata", "w") as f:
        f.write(fcontent)

def write_pkg(dirname,data):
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

def write_pkg(dirname,data):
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

def write_kpp(dirname,data):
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

def write_cal(dirname,data):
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

def write_shelfice(dirname,data):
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

def write_exf(dirname,data):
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

def write_rbcs(dirname,data):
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

def write_diags(dirname,data):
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

def write_obcs(dirname,data):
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

def copy_defaults(output_dir):
  subprocess.run(["cp", "-R", "DEFAULTS/code",f"{output_dir}/code"])

def write_sizeh(output_dir,params):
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


