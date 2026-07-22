 
  ### Atmospheric properties
  atemp0 = -20; ### Typical value based on AMPS       
  atemp0 = 273.16+atemp0; ### Convert to degrees K
  aqh0 = 1e-3; ### Typical value based on AMPS       
  lwdown0 = 300; ### Typical value based on AMPS       
  swdown0 = 0; ### Based on AMPS, typical summer value = 300, typical winter value = 0
  precip0 = 0;
  runoff0 = 0;
  Ua = -6; ### Zonal wind speed
  Va = 3; ### Meridional wind speed
  useRandTopo = experiment_parameters.rand_topo;
  
  ### Thickness of sponge layers in gridpoints  
  spongeThicknessDim = Ln;
  spongeThickness = round(spongeThicknessDim/dy(end));
  seaicespongeThicknessDim = Ln; ### Restore sea ice thickness and concentration for the whole domain
  seaiceSpongeThickness = round(seaicespongeThicknessDim/dy(end));
  
  lon_sec = -115;
  lat_sec = -71;
  [ZZ,YY] = meshgrid(zz,yy);
  [SA_east, in_ocean] = gsw_SA_from_SP(sEast,-ZZ,lon_sec,lat_sec);
  T_insitu = gsw_t_from_pt0(SA_east,tEast,-ZZ);
  CT_east = gsw_CT_from_pt(SA_east,tEast); 

  for jj = 1:Ny
      [N2_east(jj,:), pp_mid_east] = gsw_Nsquared(SA_east(jj,:),CT_east(jj,:),-zz,lat_sec);
  end


  ### Plot the relaxation temperature
  ######%%%%%%%%%%%%%%%%%%%%%%%%
  ##### DEFORMATION RADIUS #%%%%
  ######%%%%%%%%%%%%%%%%%%%%%%%%

  ### Check Brunt-Vaisala frequency using model EOS    
  pp = -rhoConst*g*zz/Pa1dbar; ### Crude pressure estimate
  N2_north = zeros(1,Nr-1);
  pp_mid_north = 0.5*(pp(1:Nr-1)+pp(2:Nr));
  for k=1:Nr-1
    N2_north(k) = -(g/rhoConst)*(densmdjwf(sNorth(k),tNorth(k),pp_mid_north(k)) - densmdjwf(sNorth(k+1),tNorth(k+1),pp_mid_north(k))) / (zz(k)-zz(k+1));
  end      
  
  ### Calculate internal wave speed and first Rossby radius of deformation
  dzData = zz(1:end-1)-zz(2:end);
  N = sqrt(N2_north);
  Cig = zeros(size(yy));
  for j=1:Ny    
    for k=1:length(dzData)
      if (zz(k) > h(1,j))        
        Cig(j) = Cig(j) + N(k)*min(dzData(k),zz(k)-h(1,j));
      end
    end
  end
  ### N.B. this is actually wrong - the wave speed should be NH/pi, whereas 
  ### here we define it as NH. Doing this results in a smaller time step,
  ### which actually seems to be closer to the stability threshold for
  ### some reason.
  Rd = Cig./(pi*abs(f0+beta*Y(1,:))); 
 
  
  
  ######%%%%%%%%%%%%%%%%%%%%%%%%%
  ##### CALCULATE TIME STEP #%%%%
  ######%%%%%%%%%%%%%%%%%%%%%%%%%     
  
  
  ### These estimates are in no way complete, but they give at least some
  ### idea of the time step needed to keep things stable. In complicated 
  ### simulations, preliminary tests may be required to estimate the
  ### parameters used to calculate these time steps.        
  
  ### Gravity wave CFL

  ### Upper bound for absolute horizontal fluid velocity (m/s)
  ### At the moment this is just an estimate
  Umax = 2;
  ### Max gravity wave speed
  cmax = max(Cig);
  ### Max gravity wave speed using total ocean depth
  cgmax = Umax + cmax;
  ### Advective CFL
  deltaT_adv = min([0.25*dx/cmax,0.25*dy/cmax]);
  ### Gravity wave CFL
  deltaT_gw = min([0.25*dx/Umax,0.25*dy/Umax]);
  ### CFL time step based on full gravity wave speed
  deltaT_fgw = min([0.25*dx/cgmax,0.25*dy/cgmax]);
    
  ### Other stability conditions
  
  ### Inertial CFL time step (Sf0<=0.5)
  deltaT_itl = 0.5/abs(f0);
  ### Time step constraint based on horizontal diffusion 
  deltaT_Ah = 0.5*min([dx dy])^2/(4*viscAh);    
  ### Time step constraint based on vertical diffusion
  deltaT_Ar = 0.5*min(dz)^2 / (4*viscAr);  
  ### Time step constraint based on biharmonic viscosity 
  deltaT_A4 = 0.5*min([dx dy])^4/(32*viscA4);
  ### Time step constraint based on horizontal diffusion of temp 
  deltaT_KhT = 0.4*min([dx dy])^2/(4*diffKhT);    
  ### Time step constraint based on vertical diffusion of temp 
  deltaT_KrT = 0.4*min(dz)^2 / (4*diffKrT);
  ### Time step size  
  deltaT = min([deltaT_fgw deltaT_gw deltaT_adv deltaT_itl deltaT_Ah deltaT_Ar deltaT_KhT deltaT_KrT deltaT_A4]);
  deltaT = round(deltaT) ;
  nTimeSteps = ceil(simTime/deltaT);
  simTimeAct = nTimeSteps*deltaT;
 
  ######%%%%%%%%%%%%%%%%%%%%%%%%%
  ######%%% SEA ICE   %%%%%%%%%%%
  ######%%%%%%%%%%%%%%%%%%%%%%%%%
  
  if (useSEAICE)
    # to store parameter names and values
    seaice_parm01 = parmlist;
    SEAICE_PARM = {seaice_parm01};

    ######%%%%%%%%%%%%%%%%%%%%%%%%%
    ######%%% SEA ICE  %%%%%%%%%%%%
    ######%% PARAMETERS %%%%%%%%%%%
    ######%%%%%%%%%%%%%%%%%%%%%%%%%
    
  # Oringinal albedos from llc_1/48th  other values from llc_2160
  # 

    SEAICEscaleSurfStress= true; # In the updated code (updated in Aug,2019),this issue has been solved. 20200121
                                 # By default, the sea ice stresses are not 
                                 # multiplied by the sea ice concentration. 
                                 # http://mailman.mitgcm.org/pipermail/mitgcm-support/2017-August/011248.html
    SEAICEwriteState   = true;
    SEAICEuseDYNAMICS  = true;
    SEAICE_multDim     = 7;
    SEAICE_dryIceAlb   = 0.8783;
  #   SEAICE_dryIceAlb   = 0.8509;
    SEAICE_wetIceAlb   = 0.7869;
  #   SEAICE_wetIceAlb   = 0.7284;
    SEAICE_drySnowAlb  = 0.9482;
  #   SEAICE_drySnowAlb  = 0.7754;
    SEAICE_wetSnowAlb  = 0.8216;
  #   SEAICE_wetSnowAlb  = 0.7753;
    SEAICE_waterDrag   = 5.5399/1000; # water-ice drag coefficient (non-dim.)
    SEAICE_drag        = 0.002;   # air-ice drag coefficient (non-dim.)
    HO                 = 0.1; 
  #   HO                 = .05;

#     SEAICE_no_slip          = false;
    SEAICE_no_slip          = true;

  #   SEAICEadvScheme         = 7;
    SEAICEadvScheme         = 33;
    SEAICEmomAdvection      = false; # Default: false
    ###SOSEdoesn't have a seaice dataset for salinity, they used this value
    ###in their estimate

    LSR_ERROR               = 1.0e-5; ### Default is 2e-4 
    SEAICEnonLinIterMax     = 10;

    MIN_ATEMP               = -50;
    MIN_TICE                = -50;
    SEAICE_area_reg         = 0.15;
    SEAICE_hice_reg         = 0.1;
    IMAX_TICE               = 6;
    SEAICE_EPS		      = 1.0e-8;
  #   SEAICE_EPS              = 2.0e-9;
    SEAICE_doOpenWaterMelt  = true;
    SEAICE_areaLossFormula  = 1;
    SEAICE_wetAlbTemp       = 0.0;
    SEAICE_saltFrac         = 0.3;
  #   SEAICE_frazilFrac       = 0.003;
    SEAICE_frazilFrac       = 0.01;
  #   SEAICE_frazilFrac       = 1.0; # frazil to sea ice conversion rate, as fraction (relative to the local freezing point of sea ice water)
    SEAICEpressReplFac = 1; ### 1 activates regularization of the pressure via the strain rate, 0 deactivates. Values between 0 and 1 are permitted.
    SEAICEdiffKhHeff   = 25*(mean([dx,dy])/2000)^2; ### Horizontal diffusion rates for sea ice properties
    SEAICEdiffKhArea   = 25*(mean([dx,dy])/2000)^2;
    SEAICEdiffKhSnow   = 25*(mean([dx,dy])/2000)^2;
    SEAICEdiffKhSalt   = 25*(mean([dx,dy])/2000)^2;
    
    ### For initial conditions
    Ai0 = 1;
    Hi0 = 1;
    Hs0 = 0.1;
    Si0 = 6; # The salinity for 1m sea ice is about 6 g/kg. Cox et al., (1974). Salinity variations in sea ice. 
    rho_i = 920; # Density of sea ice
    
    # Initial fractional sea ice cover, range[0,1]; initializes variable AREA;
    Area = Ai0.*ones(Nx,Ny);
  #   Area(:,Ny-seaiceSpongeThickness:Ny) = 0;
    # Initial sea ice thickness averaged over grid cell in meters; initializes variable HEFF;
    Heff = Hi0.*ones(Nx,Ny); 
  #   Heff(:,Ny-seaiceSpongeThickness:Ny) = 0;
    # Initial snow thickness on sea ice averaged over grid cell in meters; initializes variable HSNOW;
    Hsnow = Hs0.*ones(Nx,Ny);
    # Initial salinity of sea ice averaged over grid cell in g/m^2; initializes variable HSALT;
    Hsalt = (Si0*rho_i*Hi0).*ones(Nx,Ny); 

    uIce = zeros(Nx,Ny); ### Initial sea ice velocity
    vIce = zeros(Nx,Ny);

    AreaFile = 'AreaFile.bin';
    HeffFile = 'HeffFile.bin';
    HsnowFile = 'HsnowFile.bin';
    HsaltFile = 'HsaltFile.bin';
    uIceFile = 'uIceFile.bin';
    vIceFile = 'vIceFile.bin';  

    writeDataset(Area,fullfile(inputpath,AreaFile),ieee,prec);
    writeDataset(Heff,fullfile(inputpath,HeffFile),ieee,prec);
    writeDataset(Hsnow,fullfile(inputpath,HsnowFile),ieee,prec);
    writeDataset(Hsalt,fullfile(inputpath,HsaltFile),ieee,prec);  
    writeDataset(uIce,fullfile(inputpath,uIceFile),ieee,prec);
    writeDataset(vIce,fullfile(inputpath,vIceFile),ieee,prec); 

    seaice_parm01.addParm('SEAICEscaleSurfStress',SEAICEscaleSurfStress,PARM_BOOL);
    seaice_parm01.addParm('LSR_ERROR',LSR_ERROR,PARM_REAL);
    seaice_parm01.addParm('SEAICEnonLinIterMax',SEAICEnonLinIterMax,PARM_INT);
    seaice_parm01.addParm('SEAICEwriteState',SEAICEwriteState,PARM_BOOL);
    seaice_parm01.addParm('SEAICEuseDYNAMICS',SEAICEuseDYNAMICS,PARM_BOOL);
    seaice_parm01.addParm('SEAICE_multDim',SEAICE_multDim,PARM_INT);
    seaice_parm01.addParm('SEAICE_dryIceAlb',SEAICE_dryIceAlb,PARM_REAL);
    seaice_parm01.addParm('SEAICE_wetIceAlb',SEAICE_wetIceAlb,PARM_REAL);
    seaice_parm01.addParm('SEAICE_drySnowAlb',SEAICE_drySnowAlb,PARM_REAL);
    seaice_parm01.addParm('SEAICE_wetSnowAlb',SEAICE_wetSnowAlb,PARM_REAL);
    seaice_parm01.addParm('SEAICE_waterDrag',SEAICE_waterDrag,PARM_REAL);
    seaice_parm01.addParm('SEAICE_drag',SEAICE_drag,PARM_REAL);
    seaice_parm01.addParm('HO',HO,PARM_REAL);
    seaice_parm01.addParm('SEAICE_no_slip',SEAICE_no_slip,PARM_BOOL);
    seaice_parm01.addParm('SEAICEadvScheme',SEAICEadvScheme,PARM_INT);
    seaice_parm01.addParm('SEAICEmomAdvection',SEAICEmomAdvection,PARM_BOOL);
    seaice_parm01.addParm('MIN_ATEMP',MIN_ATEMP,PARM_REAL);
    seaice_parm01.addParm('MIN_TICE',MIN_TICE,PARM_REAL);
    seaice_parm01.addParm('SEAICE_area_reg',SEAICE_area_reg,PARM_REAL);
    seaice_parm01.addParm('SEAICE_hice_reg',SEAICE_hice_reg,PARM_REAL);
    seaice_parm01.addParm('IMAX_TICE',IMAX_TICE,PARM_INT);
    seaice_parm01.addParm('SEAICE_EPS',SEAICE_EPS,PARM_REAL);
    seaice_parm01.addParm('SEAICE_doOpenWaterMelt',SEAICE_doOpenWaterMelt,PARM_BOOL);
    seaice_parm01.addParm('SEAICE_areaLossFormula',SEAICE_areaLossFormula,PARM_INT);
    seaice_parm01.addParm('SEAICE_wetAlbTemp',SEAICE_wetAlbTemp,PARM_REAL);
    seaice_parm01.addParm('SEAICE_saltFrac',SEAICE_saltFrac,PARM_REAL);
    seaice_parm01.addParm('SEAICE_frazilFrac',SEAICE_frazilFrac,PARM_REAL);
    seaice_parm01.addParm('SEAICEpressReplFac',SEAICEpressReplFac,PARM_REAL);    
    seaice_parm01.addParm('SEAICEdiffKhHeff',SEAICEdiffKhHeff,PARM_REAL);   
    seaice_parm01.addParm('SEAICEdiffKhArea',SEAICEdiffKhArea,PARM_REAL);   
    seaice_parm01.addParm('SEAICEdiffKhSnow',SEAICEdiffKhSnow,PARM_REAL);   
    seaice_parm01.addParm('SEAICEdiffKhSalt',SEAICEdiffKhSalt,PARM_REAL);   
    seaice_parm01.addParm('HeffFile',HeffFile,PARM_STR);
    seaice_parm01.addParm('AreaFile',AreaFile,PARM_STR);
    seaice_parm01.addParm('HsnowFile',HsnowFile,PARM_STR);
    seaice_parm01.addParm('HsaltFile',HsaltFile,PARM_STR);
    seaice_parm01.addParm('uIceFile',uIceFile,PARM_STR);
    seaice_parm01.addParm('vIceFile',vIceFile,PARM_STR);

    ######%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
    ##### WRITE THE 'data.seaice' FILE #%%
    ######%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
    write_data_seaice(inputpath,SEAICE_PARM,listterm,realfmt);  
    
  end
  
  
  ######%%%%%%%%%%%%%%%%%%%
  ##### LAYERS SET-UP #%%%%
  ######%%%%%%%%%%%%%%%%%%%
  
  if (useLAYERS)

    ### To store parameter names and values
    layers_parm01 = parmlist;
    LAYERS_PARM = {layers_parm01};


  ### Set boundary velocities and temperatures
  if (useSEAICE)
    useSeaiceSponge = true;
    obcs_parm01.addParm('useSeaiceSponge',useSeaiceSponge,PARM_BOOL);
  else 
    useSeaiceSponge = false;
  end


  if (useSEAICE)

    ### Northern boundary conditions for sea ice
    Ai0 = 0;
    Hi0 = 0;
    Hs0 = 0;
    Si0 = 0;
    SIu0 = 0;
    SIv0 = 0;
                
    OBNa = Ai0.*ones(Nx,1);
    OBNh = Hi0.*ones(Nx,1);
    OBNsn = Hs0.*ones(Nx,1); 
    OBNsl = Si0.*ones(Nx,1); 
    OBNuice = SIu0.*ones(Nx,1); 
    OBNvice = SIv0.*ones(Nx,1);
    
    writeDataset(OBNa,fullfile(inputpath,'OBNaFile.bin'),ieee,prec);
    writeDataset(OBNh,fullfile(inputpath,'OBNhFile.bin'),ieee,prec);
    writeDataset(OBNsn,fullfile(inputpath,'OBNsnFile.bin'),ieee,prec);
    writeDataset(OBNsl,fullfile(inputpath,'OBNslFile.bin'),ieee,prec);
    writeDataset(OBNuice,fullfile(inputpath,'OBNuiceFile.bin'),ieee,prec);
    writeDataset(OBNvice,fullfile(inputpath,'OBNviceFile.bin'),ieee,prec);
    obcs_parm01.addParm('OBNaFile','OBNaFile.bin',PARM_STR);
    obcs_parm01.addParm('OBNhFile','OBNhFile.bin',PARM_STR);
    obcs_parm01.addParm('OBNsnFile','OBNsnFile.bin',PARM_STR);
    obcs_parm01.addParm('OBNslFile','OBNslFile.bin',PARM_STR);
    obcs_parm01.addParm('OBNuiceFile','OBNuiceFile.bin',PARM_STR);
    obcs_parm01.addParm('OBNviceFile','OBNviceFile.bin',PARM_STR);


    
    
  end


  if (useSeaiceSponge)
    T_relaxinner = 864000/10;
    T_relaxbound = 43200/6;
    Arelaxobcsinner = T_relaxinner;
    Arelaxobcsbound = T_relaxbound;
    Hrelaxobcsinner = T_relaxinner;
    Hrelaxobcsbound = T_relaxbound;
    SLrelaxobcsinner = T_relaxinner;
    SLrelaxobcsbound = T_relaxbound;
    SNrelaxobcsinner = T_relaxinner;
    SNrelaxobcsbound = T_relaxbound;
    obcs_parm05.addParm('seaiceSpongeThickness',seaiceSpongeThickness,PARM_INT);
    obcs_parm05.addParm('Arelaxobcsinner',Arelaxobcsinner,PARM_REAL);
    obcs_parm05.addParm('Arelaxobcsbound',Arelaxobcsbound,PARM_REAL);
    obcs_parm05.addParm('Hrelaxobcsinner',Hrelaxobcsinner,PARM_REAL);
    obcs_parm05.addParm('Hrelaxobcsbound',Hrelaxobcsbound,PARM_REAL);
    obcs_parm05.addParm('SLrelaxobcsinner',SLrelaxobcsinner,PARM_REAL);
    obcs_parm05.addParm('SLrelaxobcsbound',SLrelaxobcsbound,PARM_REAL);
    obcs_parm05.addParm('SNrelaxobcsinner',SNrelaxobcsinner,PARM_REAL);
    obcs_parm05.addParm('SNrelaxobcsbound',SNrelaxobcsbound,PARM_REAL);
  end
end
