import utils.constants as constants
import ipdb

def format_list(list,format):
   return 0  
def format_param(paramName,param):
  ### Load parameter properties
  paramVal = param['value']
  paramType = param['type']
  
  ### Write the parameter based on its type
  if paramType == constants.types['PARM_INT']:
    paramStr = paramVal;
  elif paramType == constants.types['PARM_REAL']:
    paramVal = float(paramVal)
    paramStr = f"{paramVal:.8e}";
  elif paramType == constants.types['PARM_STR']:
    paramStr = f"\'{paramVal}\'"
  elif paramType == constants.types['PARM_BOOL']:
      if paramVal:
          paramStr = ".TRUE.";
      else:
          paramStr = ".FALSE.";
  elif paramType == constants.types['PARM_INTS']:
    paramStr = list2str(paramVal,'%d');
  elif paramType == constants.types['PARM_REALS']:
    paramStr = list2str(paramVal,".8e");
  else:
    print(f"{paramName} INCORRECT TYPE")
    print(paramVal)
    print(paramType)
    exit()
  return f" {paramName}={paramStr}\r\n"
