from . import constants as constants
import ipdb

def format_list(l,format):
   if format == '01d':
      l = [ int(x) for x in l]
   formatted = [f"{x:{format}}" for x in l]
   out = []
   for i in range(len(l)):
      out.append(formatted[i])
      if i != len(l)-1:
         out.append(', ')
      if i%10==9:
         out.append('\r\n    ')
   return "".join(out)  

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
     paramStr = format_list(paramVal,'01d');
  elif paramType == constants.types['PARM_REALS']:
     paramStr = format_list(paramVal,".8e");
  else:
    print(f"{paramName} INCORRECT TYPE")
    print(paramVal)
    print(paramType)
    exit()
  return f" {paramName}={paramStr},\r\n"
