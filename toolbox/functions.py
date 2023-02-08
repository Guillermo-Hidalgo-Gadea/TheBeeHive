##########################################################################################
#                                       TheBeeHive
# A python toolkit for remote control of a Windows PC-cluster for distributed computing
#                           (C) 2023 GuillermoHidalgoGadea.com
##########################################################################################

import os, toml, ssl, smtplib

### HELPER FUNCTIONS
def intro(beequeen, workerbees):
    
    print(f'''
##########################################################################################
                            Bzzz - Welcome to The BeeHive
                            (c) 2022 GuillermoHidalgoGadea.com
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
                            (c) 2022 GuillermoHidalgoGadea.com
##########################################################################################

''')
    return 

def send_email_notification(config, message):

    # read email configurations
    settings = toml.load(config)
    server = settings['server']
    login = settings['login']
    password = settings['password']
    receiver = 'guillermo.hidalgogadea@rub.de'
    port = 465 
    
    # Create a secure SSL context
    context = ssl.create_default_context()
    with smtplib.SMTP_SSL(server, port, context=context) as server:
        server.login(login, password)
        server.sendmail(login, receiver, message)
    
    return

def read_colony(configfile):
    colony = toml.load(configfile)
    return colony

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

    metadata  = os.path.join(dir, 'metadata.txt')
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

def video_conversion(dir):
    '''
    scrap tmp files to pass to BINtoAVI as conversion job
    '''

    # scrap directory for files
    ext ='.tmp'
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
    print('create_BINtoAVI_Instructions')
    instructions = os.path.join(dir,'instructions.txt')
    metadata = map_to_localpath(create_BINtoAVI_Metadata(dir, fps=framerate))
    video_list = video_conversion(dir)

    doc = open(instructions,'w+')
    doc.write(f'''{metadata}
{video_list}
''')
    doc.close()

    return instructions

def create_BINtoAVI_Job(wd, app, workerbee, instructions):
    '''
    create and save job instructions to send to workerbee
    overwrite statuslog after job is finished
    '''
    print('create_BINtoAVI_Job')
    job = os.path.join(wd, (workerbee+'_BINtoAVI_job.bat').replace(os.sep, ''))
    logfile = os.path.join(os.path.dirname(instructions), 'statuslog.txt')
    myBat = open(job,'w+')
    myBat.write(f'''@echo off
    :: report workerbee on task with status = 2
    echo 2 > {map_to_localpath(logfile)}
    {app} < {map_to_localpath(instructions)}
    :: report workerbee ready for cleanup with status = 3
    echo 3 > {map_to_localpath(logfile)}
    ''')
    myBat.close()

    return job

def BINtoAVI(wd, workerbee, colony):
    '''
    This functions generates a BINtoAVI job for a given workerbee
    '''
    print('BINtoAVI')
    # read colony parameters
    app = colony[os.path.normpath(workerbee)]['app']
    disk = colony[os.path.normpath(workerbee)]['disk'] + '$'
    remote_dir = workerbee + r"\\" + disk
    framerate = colony[os.path.normpath(workerbee)]['framerate']
    # create BINtoAVI instructions
    instructions = create_BINtoAVI_Instructions(remote_dir, framerate)
    # create BINtoAVI job
    job = create_BINtoAVI_Job(wd, app, workerbee, instructions)

    return job

def create_BeeQueen_command(wd, workerbee, duty, job):
    print('create_command')
    if duty == "Robocopy":
        command =  os.path.join(wd, (workerbee+'_'+duty+'_command.bat').replace(os.sep, ''))
        myBat = open(command,'w+')
        myBat.write(f'{job}')
        myBat.close()
    else:
        command =  os.path.join(wd, (workerbee+'_'+duty+'_command.bat').replace(os.sep, ''))
        myBat = open(command,'w+')
        myBat.write(f'psexec {workerbee} -c {job}')
        myBat.close()

    return command

def check_client_status(workerbee, colony):
    '''
    TODO Status logging required to avoid conflicting parallel jobs
    1: 
    2: 
    3: ready for robocopy
    4: ready for video compression
    5: ready to import into project
    '''
    # read colony parameters
    disk = colony[os.path.normpath(workerbee)]['disk'] + '$'
    dir = workerbee + r"\\" + disk
    status = colony[os.path.normpath(workerbee)]['status']
    # check status on local logfile
    statuslog = open(os.path.join(dir, 'statuslog.txt'), 'r')
    for line in statuslog.readlines():
        for i in line:
            if i.isdigit() == True:
                status_log = i
    # update status on colony
    if status == status_log:
        pass
    else:
        status = status_log
        # TODO write to colony
    
    return int(status)

def Robocopy(wd, workerbee, colony):
    '''
    This function creates a robocopy job to send to the workerbee in question. 
    ERROR: Moving files from the parent directory causes trouble with permissions, instead copy all
    data in a DataDump folder and then move everything inside.
    ERROR: trying to turn this around and use yangmei to pull instead of push shows same access denied issue
    Trying again original job with account info
    Alternative 1: run local script in D:/
    Alternative 2: run robocopy job over breadnut, this works now for calamondin, achira broken since update...
    '''

    #source = colony[os.path.normpath(workerbee)]['disk'] + r':'
    source = colony[os.path.normpath(workerbee)]['source']
    destination = colony[os.path.normpath(workerbee)]['destination']
    logfile = os.path.join(source, 'statuslog.txt')

    job = os.path.join(wd, (workerbee+'_robocopy_job.bat').replace(os.sep, ''))
    myBat = open(job,'w+')
    myBat.write(f'''@ echo off
:: set source and destination variables
set SOURCE={source}
set DESTINATION={destination}
:: start robocopy transfer
::robocopy %SOURCE% %DESTINATION% /MOVE /MT:100 /V /NODCOPY /A-:RASHCNET /XD "{source}\$RECYCLE.BIN" /XD "{source}\System Volume Information" /XF "metadata*" /XF "statuslog*" /XF "*.exe" /XF "*.bat" /XF "*.tmp" 
robocopy %SOURCE% %DESTINATION% /MOVE /S /E /R:3 /W:2 /MT:100 /TEE /ETA /V /A-:SH /XD "%SOURCE%\$RECYCLE.BIN" /XD "%SOURCE%\System Volume Information" /XF "metadata*" /XF "statuslog*" /XF "*.exe" /XF "*.bat" /XF "*.tmp"
:: report workerbee empty with status = 4
echo 4 > {logfile}
''')
    myBat.close()
    return job

def SortVideos():
    # TODO sort videos by behavior, calibration, reference etc
    return

def VideoCompression(destination, workerbee, duty, colony):
    # TODO send python script to workerbee and run locally
    return

def CleanUncompressed():
    # check compression worked
    # remove uncompressed files
    return