##########################################################################################
#                                       TheBeeHive
# A python toolkit for remote control of a Windows PC-cluster for distributed computing
#                           (C) 2023 GuillermoHidalgoGadea.com
##########################################################################################

import os, toml, ssl, smtplib

### HELPER FUNCTIONS
def clean(wd):
    old = os.listdir(wd)
    for e in old:
        os.remove(os.path.join(wd, e))
    return

def read_colony(configfile):
    colony = toml.load(configfile)
    return colony

def check_client_status(workerbee, colony):
    '''
    Status logging required to avoid conflicting parallel jobs
    0: IDLE, 1:BINtoAVI, 2:cleanTMP, 3:Robocopy, 4:Compression, 5:CleanSnippets 
    TODO fix redundant status logging in colony and in client disk 
    '''
    # read colony parameters
    disk = colony[os.path.normpath(workerbee)]['disk'] + '$'
    dir = workerbee + r"\\" + disk
    status = colony[os.path.normpath(workerbee)]['status']

    # check status on local logfile
    try: 
        statuslog = open(os.path.join(dir, 'statuslog.txt'), 'r')
        for line in statuslog.readlines():
            for i in line:
                if i.isdigit() == True:
                    status_log = i
    except:
        print('Could not read workerbee local status')

    # update status on colony
    if status == status_log:
        pass
    else:
        status = status_log
        # TODO write to colony
    
    return str(status)

def intro(beequeen, workerbees):
    
    print(f'''
##########################################################################################
                            Bzzz - Welcome to The BeeHive
                            (c) 2023 GuillermoHidalgoGadea.com
##########################################################################################

BeeQueen {beequeen} will be running some remote commands on following WorkerBees:
''')
    for workerbee in workerbees:
        print(workerbee)

    return

def end(beequeen, workerbees):

    print(f'''
BeeQueen {beequeen} finished remote commanding following WorkerBees:
''')

    for workerbee in workerbees:
        print(workerbee)

    print('''
##########################################################################################
                            Bzzz - Thanks for using The BeeHive
                            (c) 2023 GuillermoHidalgoGadea.com
##########################################################################################

''')
    return 

def send_email_notification(config, command_list, timestamp):

    # read email configurations
    settings = toml.load(config)
    server = settings['server']
    login = settings['login']
    password = settings['password']
    receiver = 'guillermo.hidalgogadea@rub.de'
    port = 465 

    # create email
    commands = ('\n').join(command_list)
    message = f'''\
Subject: Bzzz - Update from The BeeHive 

###########################################
            Bzzz - Welcome to The BeeHive!
            Check it on GitLab, it's open source.
###########################################

Timestamp: {timestamp}
The BeeQueen just triggered the following commands: 
{commands}

###########################################
            Bzzz - Thanks for using The BeeHive
            (c) 2023 GuillermoHidalgoGadea.com
###########################################
'''
    
    # Create a secure SSL context
    context = ssl.create_default_context()
    with smtplib.SMTP_SSL(server, port, context=context) as server:
        server.login(login, password)
        server.sendmail(login, receiver, message)
    
    return

def update_colony(edits, configfile):
    # read config
    colony = toml.load(configfile)
    # change config
    for key, value in edits.items():
        colony[key] = value
    # dump config
    with open(configfile, 'w') as f:
        new_toml_string = toml.dump(colony, f)
    return 

def map_to_localpath(dir):
    '''
    transform remote netowrk paths such as \\cardon.ikn.psy.rub.de\\D$\\UserData\\file.txt into D:\\Userdata\\file.txt
    assuming remote paths are given with 'disk$' specification
    '''

    remote = '$'
    local = ':'
    if remote in dir:
        #print('remote path detected')
        # slice dir by disk
        sliced = dir.split(os.sep)
        index = [idx for idx, s in enumerate(sliced) if remote in s][0]
        localpath = os.path.join(*sliced[index:]) # use 'splat' operator to unpack list
    else:
        print(f'No remote paths detected')
        localpath = dir

    try:
        mapped = localpath.replace(remote, local)
    except:
        mapped = localpath

    return mapped

def create_BINtoAVI_Metadata(dir, fps=50):
    '''
    create or overwrite a metadata file specific for BINtoAVI
    '''

    metadata  = os.path.join(dir, 'config.txt')
    doc = open(metadata,'w+')
    doc.write(f'''
Filename={map_to_localpath(metadata)}
Framerate={fps}
ImageHeight=1080
ImageWidth=1440
ColorVideo=1
chosenVideoType=MJPG
h264bitrate=30000000
mjpgquality=85
maxVideoSize=4
maxRAM=30
VideoPath=D:\ '''
    )
    doc.close()
    
    return metadata

def file_scrapper(dir, ext):
    '''
    scrap files to pass to BINtoAVI and cleanTMP
    '''

    # scrap directory for files
    tmpfiles = []
    for root, dirs, files in os.walk(dir):
        tmp = [os.path.join(root, file) for file in files if ext in file]
        tmpfiles.append(tmp)
    flat_list = [map_to_localpath(item) for sublist in tmpfiles for item in sublist if r"$RECYCLE.BIN" not in item]
    string = ('+').join(flat_list)

    if string == "": # empty list of videos
        string = 'No Videos Found...'
    else:
        pass

    return string

def create_BINtoAVI_Instructions(dir, framerate):
    '''
    create local instructions file on workerbee with pre-defined structure for BINtoAVI inputs
    '''
    instructions = os.path.join(dir,'instructions.txt')
    metadata = map_to_localpath(create_BINtoAVI_Metadata(dir, fps=framerate))
    video_list = file_scrapper(dir, '.tmp')

    doc = open(instructions,'w+')
    doc.write(f'''{metadata}
{video_list}
''')
    doc.close()

    return instructions

def create_cleanTMP_Instructions(dir, cleanup):
    '''
    This function creates a file listing tmp files to delete after BINtoAVI
    '''
    cleanTMP = os.path.join(dir,'cleanTMP.txt')
    if cleanup:
        tmp_list = file_scrapper(dir, '.tmp').split('+')
        print('Cleaning after .tmp files: on')
    else:
        tmp_list = []
        print('Cleaning after .tmp files: off')
    doc = open(cleanTMP,'w+')
    doc.write("\n".join(tmp_list))
    doc.close()
    return cleanTMP

def create_BINtoAVI_Job(wd, app, workerbee, instructions, cleanTMP):
    '''
    create and save job instructions to send to workerbee
    start BINtoAVI, remove raw files in cleanup, and overwrite statuslog after job is finished
    '''
    job = os.path.join(wd, (workerbee+'_BINtoAVI_job.bat').replace(os.sep, ''))
    logfile = os.path.join(os.path.dirname(instructions), 'statuslog.txt')
    myBat = open(job,'w+')
    myBat.write(f'''@echo off
:: report busy workerbee
echo 9 > {map_to_localpath(logfile)}
:: start BINtoAVI with local instructions
{app} < {map_to_localpath(instructions)}
:: workerbee ready for cleanup
echo Cleaning old .tmp files...
for /f "delims=" %%f in ({map_to_localpath(cleanTMP)}) do (ECHO delete %%f & del "%%f") 
echo ... Done!
:: report workerbee ready for robocopy
echo 0 > {map_to_localpath(logfile)}
''')
    myBat.close()

    return job

def BINtoAVI(wd, workerbee, colony):
    '''
    This functions generates a BINtoAVI job for a given workerbee
    '''
    print(f'\nBzzz...\nRunning BINtoAVI on WorkerBee: {workerbee}')

    # read colony parameters
    app = colony[os.path.normpath(workerbee)]['app']
    framerate = colony[os.path.normpath(workerbee)]['framerate']
    cleanup = colony[os.path.normpath(workerbee)]['cleanup']
    disk = colony[os.path.normpath(workerbee)]['disk'] + '$'
    remote_dir = workerbee + r"\\" + disk
    
    # create BINtoAVI instructions
    instructions = create_BINtoAVI_Instructions(remote_dir, framerate)
    
    # create cleanup script
    cleanTMP = create_cleanTMP_Instructions(remote_dir, cleanup)
    # The system cannot find the file \\achira.ikn.psy.rub.de\\D$\cleanTMP.txt.
    # create BINtoAVI job
    job = create_BINtoAVI_Job(wd, app, workerbee, instructions, cleanTMP)

    return job

def Robocopy(wd, workerbee, colony):
    '''
    This function creates a robocopy job to send to the workerbee in question. 
    
    ERROR 5 (0x00000005) Creating Destination Directory \\yangmei.ikn.psy.rub.de\E\ForagingPlatformsArena_local\DataDump\
    Access is denied.
    Alternative 1: running same command by doubleclick -- same error!
    Alternative 2: create the file locally in workerbee and execute it via bat job TODO 
    Alternative 3: run robocopy job over breadnut, this works now for calamondin, achira broken since update...
    Alternative 4: remove TEE
    '''
    print(f'\nBzzz...\nRunning Robocopy on WorkerBee: {workerbee}')

    # get workerbee parameters
    disk = colony[os.path.normpath(workerbee)]['disk'] + '$'
    remote_dir = workerbee + r"\\" + disk
    source = colony[os.path.normpath(workerbee)]['source']
    destination = colony[os.path.normpath(workerbee)]['destination']
    logfile = os.path.join(source, f'\statuslog.txt')

    # patch TODO CAUTION, SECURITY BREACH
    secretpath = r"C:\Users\hidalggc\sciebo\secret_patch.toml"
    secret = toml.load(secretpath)
    psw = secret['password']
    usr = secret['user']
    # TODO run NET USE directly, not from BAT to leave no trace of alphanumeric password

    # prepare robocopy
    robocopy = os.path.join(remote_dir,'robocopy.bat')
    myBat = open(robocopy,'w+')
    myBat.write(f'''@echo OFF

:: report workerbee busy
echo 9 > {logfile}

:: map network destination
NET USE O: "{destination}" {psw} /user:{usr}

:: start robocopy transfer not /A-:RASHCNET /ZB
robocopy {source} O: /MOVE /256 /S /E /MT:8 /V /A-:SH /R:5 /W:5 /XD "{source}\$RECYCLE.BIN" /XD "{source}\System Volume Information" /XF "config*" /XF "statuslog*" /XF "*.exe" /XF "*.bat" /XF "*.tmp"

:: delete network mapping
NET USE /delete O:

:: report workerbee done with robocopy
echo 0 > {logfile}
''')
    myBat.close()

    # prepare job
    job = os.path.join(wd, (workerbee+'_robocopy_job.bat').replace(os.sep, ''))
    myBat = open(job,'w+')
    myBat.write(f'{os.path.join(source,"/robocopy.bat")}')
    myBat.close()

    return job

def VideoCompression(wd, workerbee, colony):
    '''
    This function prepares and runs a video compression script on designated workerbees
    '''

    print(f'\nBzzz...\nRunning VideoCompression on WorkerBee: {workerbee}')
    
    # get app path and other parameters
    app = colony[os.path.normpath(workerbee)]['app']
    dir = workerbee + r"\\" + os.path.dirname(app)[0] + '$'
    logfile = os.path.join(dir, 'statuslog.txt')
    sourcedir = colony[os.path.normpath(workerbee)]['sourcedir']
    outputdir = colony[os.path.normpath(workerbee)]['outputdir']
    projectname = colony[os.path.normpath(workerbee)]['projectname']
    extension = colony[os.path.normpath(workerbee)]['extension']
    crf = colony[os.path.normpath(workerbee)]['crf']
    cam_assignement = colony[os.path.normpath(workerbee)]['cam_assignement']

    # prepare config file in same directory as the app
    configpath  = os.path.join(dir, 'config.yaml')
    doc = open(configpath,'w+')
    doc.write(f'''# video compression paramenters
sourcedir: '{sourcedir}'
outputdir: '{outputdir}'
projectname: '{projectname}'
extension: '{extension}'
crf: '{crf}'
cam_assignement: {cam_assignement}
''')
    doc.close()

    # prepare video compression job
    job = os.path.join(wd, (workerbee+'_videocompression_job.bat').replace(os.sep, ''))
    myBat = open(job,'w+')
    myBat.write(f'''@ echo off
:: report workerbee busy
echo 9 > {map_to_localpath(logfile)}
:: start video compression
call {app}
:: report workerbee done and ready
echo 0 > {map_to_localpath(logfile)}
::pause
''')
    myBat.close()

    return job

def CleanUncompressed():
    # check compression videos
    # match with snippets
    # remove uncompressed files
    return

def create_BeeQueen_command(wd, workerbee, job):
    '''
    This function transforms the job previously created into a PsExec command
    see docs: https://learn.microsoft.com/en-us/sysinternals/downloads/psexec
    '''
    command =  os.path.join(wd, (workerbee+'_command.bat').replace(os.sep, ''))
    myBat = open(command,'w+')
    
    if 'robocopy' in job:
        cmd = open(job, "r").read()
        myBat.write(f'psexec -h {workerbee} {cmd}')
    else:
        myBat.write(f'psexec {workerbee} -c -f {job}')

    myBat.close()

    return command
