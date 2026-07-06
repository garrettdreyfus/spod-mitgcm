def new_experiment(run_directory,batch_name,experiment_name,experiment_parameters):

  builddir = 'build'
  codedir = 'code'
  inputdir = 'input'
  resultsdir = 'results'  

  # List terminator character for parameter files - may be '/' or '&'
  # depending on operating system
  listterm = '&'

  # Line feed character - important for .sh shell script files
  # On unix this probably need to be '\n', in windows '\r\n\'
  lf = '\n'    

  nSx = 1 ### no. of tiles per processor in x-direction
  nSy = 1 ### no. of tiles per processor in y-direction
  nTx = 1 ### no. of threads per processor in x-direction
  nTy = 1 ### no. of threads per processor in y-direction
  OLx = 3 ### no. of overlapping x-gridpoints per tile
  OLy = 3 ### no. of overlapping y-gridpoints per tile    



  ### These parameters are most likely to vary between experiments
  ### vvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvv

  ### Set-up for Hoffman2
  opt_file = 'hoffman2_ucla' ### options file name
  use_mpi = true ### set true for parallel processing
  use_pbs = true ### set true for execution via PBS
  cluster = 'hoffman2'
  exclusive=true
  queue = 'all.q'
  sNx = 16 ### no. of x-gridpoints per tile
  sNy = 25 ### no. of y-gridpoints per tile

  nPx = 12 ### no. of processors in x-direction
  nPy = 6 ### no. of processors in y-direction

  Nr = 91 ### no. of z-gridpoints

  ### Uploading/downloading parameters 
  username = 'astewart'
  clustername = 'caolila.atmos.ucla.edu'
  toolsdir = '/data2/garrett/MITgcm_CS/tools/'
  clusterdir = fullfile('/data2/garrett/MITgcm_CS/experiments/',batch_name)      

  ### Paths to sub-directories
  dirpath = fullfile(runsdir,batch_name)
  exppath = fullfile(dirpath,exp_name)
  buildpath = fullfile(exppath,builddir)
  codepath =  fullfile(exppath,codedir)
  inputpath = fullfile(exppath,inputdir)
  resultspath = fullfile(exppath,resultsdir)
  if exist(exppath, 'dir')
    rmdir(exppath,'s')
  end
  ### We have to use MPI if we're using PBS
  if (use_pbs)
    use_mpi = true    
  end

  ### If use_mpi is false then we can only have one processor
  if ((use_mpi == false) && ((nPx~=1) || (nPy~=1)))
    error('Only one processor allowed for non-MPI computation')
  end

  ### Calculate total grid size and number of nodes
  Nx = sNx*nSx*nPx
  Ny = sNy*nSy*nPy
  nodes = nPx*nPy



  ###%%%%%%%%%%%%%%%%%%%%
  ###%% DIRECTORIES %%%%%
  ###%%%%%%%%%%%%%%%%%%%%


  ### Open experiment top-level directory
  [dir_success,dir_msg,dir_msgid] = mkdir(exppath)
  if (dir_success == 0)
    error(strcat(['Could not open ',exp_name,' : ',num2str(dir_msgid),' : ',dir_msg]))
  end


  ### Open sub-directories
  subdirnames = {builddir,codedir,inputdir,resultsdir}
  for n=1:1:length(subdirnames)     
    [dir_success,dir_msg,dir_msgid] = mkdir(exppath,subdirnames{n})
    if (dir_success == 0)
      error(strcat(['Could not open ',exppath,subdirnames{n},' : ',num2str(dir_msgid),' : ',dir_msg]))
    end
  end


  ###%%%%%%%%%%%%%%%%%%%%
  ###%% INPUT FILES %%%%%
  ###%%%%%%%%%%%%%%%%%%%%


  ### Copy other files across
  codelist = dir('./DEFAULTS/input/')
  for n=1:1:length(codelist)
    ### Ignore hidden files
    if (codelist(n).name(1) == '.')
      continue
    end    
    copyfile(fullfile('./DEFAULTS/input/',codelist(n).name),fullfile(inputpath,codelist(n).name))
  end   

  ### Generate experiment input files ('data','data.seaice', etc.)
  nTimeSteps = setParams(exp_name,inputpath,codepath,listterm,Nx,Ny,Nr,experiment_parameters)  

  ### Generate 'eedata'
  create_eedata(inputpath,listterm,nTx,nTy)     


  ###%%%%%%%%%%%%%%%%%%%
  ###%% CODE FILES %%%%%
  ###%%%%%%%%%%%%%%%%%%%


  ### Generate SIZE.h and just copy other code files
  createSIZEh(codepath,sNx,sNy,nSx,nSy,nPx,nPy,OLx,OLy,Nr)
  codelist = dir('./DEFAULTS/code/')
  for n=1:1:length(codelist)
    if (codelist(n).name(1) == '.')
      continue
    end
    copyfile(fullfile('./DEFAULTS/code/',codelist(n).name),fullfile(codepath,codelist(n).name))
  end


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
  comptime = alpha*(sNx+OLx)*(sNy+OLy)*Nr*nTimeSteps
  

  ###%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
  ###%% CREATE SHELL FILE FOR BUILDING MITGCM %%%%%
  ###%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%


  ### Build commands - depend on whether MPI is used
  if (use_mpi)
    mpistr = '-mpi '
  else 
    mpistr = ''
  end
  buildcommands = strcat([...    
    'rm my_opt_file',lf,...
    'ln -s ',fullfile(toolsdir,'build_options',opt_file),' my_opt_file',lf, ...
    fullfile(toolsdir,'genmake2'),' ',mpistr,'-mods=../code -of=my_opt_file -rootdir=/u/scratch/g/gdf/MITgcm/',lf, ...
    'make depend',lf, ...
    'make --always-make -j 2',lf,])

  ### Create the 'build' shell file
  fid = fopen(fullfile(buildpath,'build.sh'),'w')
  if (fid == -1)
    error('Could not open build script for writing')
  end
  fprintf(fid,buildcommands)
  fclose(fid)


  ###%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
  ###%% CREATE SHELL FILE FOR RUNNING MITGCM %%%%%
  ###%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%cl%%%%%%%%%%%


  ### Commands to link input and build folders to results folder
  runcommands = [...
    'ln -s ../',inputdir,'/* ./ ',lf, ...
    'ln -s ../',builddir,'/mitgcmuv ',lf]


  ### Execution command depends on whether MPI is used
  createPBSfile(resultspath,exp_name,nodes,queue)
  runcommands = [runcommands,'qsub run_mitgcm > output.txt',lf]

  ### Create the 'run' shell file
  fid = fopen(fullfile(resultspath,'run.sh'),'w')
  if (fid == -1)
    error('Could not open run script for writing')
  end
  fprintf(fid,runcommands)
  fclose(fid)

  ### Copy other files across
  resultslist = dir('./DEFAULTS/results/')
  for n=1:1:length(resultslist)
    ### Ignore hidden files and run script template
    if ((resultslist(n).name(1) == '.') || strcmp(resultslist(n).name,'run_mitgcm'))
      continue
    end    
    copyfile(fullfile('./DEFAULTS/results/',resultslist(n).name),fullfile(resultspath,resultslist(n).name))
  end    


  ###%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
  ###%% CREATE SHELL FILE FOR COMPILING AND RUNNING MITGCM %%%%%
  ###%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%


  ### A file to build and run MITgcm, for user convenience if they're
  ### confident that everything is set up correctly

  ### Commands to link input and build folders to results folder
  commands = [...
    'cd ./',builddir,'/',lf, ...
    'sh build.sh',lf, ...
    'cd ../',resultsdir,'/ ',lf, ...
    'sh run.sh',lf ]

  ### Create the 'run' shell file
  fid = fopen(fullfile(exppath,'build_and_run.sh'),'w')
  if (fid == -1)
    error('Could not open run script for writing')
  end
  fprintf(fid,commands)
  fclose(fid)


  ###%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
  ###%% CREATE SHELL FILES FOR UPLOADING AND DOWNLOADING %%%%%
  ###%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%


  ### Upload command
  upcommand = [...
    'rsync -av --update ',...
    '../',exp_name,' ', ...
    username,'@',clustername,':',clusterdir]


  fid = fopen(fullfile(exppath,'upload_to_cluster.sh'),'w')
  if (fid == -1)
    error('Could not open run script for writing')
  end
  fprintf(fid,upcommand)
  fclose(fid)

  ### Download command
  downcommand = [...
    'rsync -av --update ', ...
    username,'@',clustername,':', ...
    fullfile(clusterdir,exp_name,resultsdir),'/* ', ...
    './results/ \n']  

  fid = fopen(fullfile(exppath,'download_from_cluster.sh'),'w')
  if (fid == -1)
    error('Could not open run script for writing')
  end
  fprintf(fid,downcommand)  
  fclose(fid)

  remoteruncommand = [...
		       'ssh ',username,'@',clustername,' '' sh ',clusterdir,'build_and_run.sh '' ' ]
  fid = fopen(fullfile(exppath,'remote_run.sh'),'w')
  if (fid == -1)
    error('Could not open run script for writing')
  end
  fprintf(fid,downcommand)  
  fclose(fid)

