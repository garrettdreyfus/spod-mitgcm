from utils.format_param import format_param
import ipdb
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

