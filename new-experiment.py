def new_experiment(run_directory,batch_name,experiment_name,experiment_parameters):


      
  ### Calculate total grid size and number of nodes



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

