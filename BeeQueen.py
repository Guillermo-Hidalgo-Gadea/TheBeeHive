##########################################################################################
#                                       TheBeeHive
# A python toolkit for remote control of a Windows PC-cluster for distributed computing
#                           (C) 2022 GuillermoHidalgoGadea.com
##########################################################################################

import os, toml, time, smtplib, ssl, numpy
from natsort import natsorted, ns

# TODO consider outsourcing helper functions to multiple modules, see comp.py

# helper functions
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
    create instructions on workerbee with pre-defined structure for BINtoAVI inputs
    '''
    instructions = os.path.join(dir,'instructions.txt')
    metadata = map_to_localpath(create_BINtoAVI_Metadata(dir, fps=framerate))
    video_list = video_conversion(dir)

    doc = open(instructions,'w+')
    doc.write(f'''{metadata}
{video_list}
''')
    doc.close()

    return instructions

def create_BINtoAVI_Job(app, duty, workerbee, instructions):
    '''
    create and save job instructions to send to workerbee
    overwrite statuslog after job is finished
    '''
    job = os.path.join(wd, (workerbee+'_'+duty+'_job.bat').replace(os.sep, ''))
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

def BINtoAVI(remote_dir, app, duty, workerbee, framerate = 50):
    # create BINtoAVI instructions
    instructions = create_BINtoAVI_Instructions(remote_dir, framerate)

    # create BINtoAVI job
    job = create_BINtoAVI_Job(app, duty, workerbee, instructions)
    return job

def create_BeeQueen_command(wd, workerbee, duty, job):
    command =  os.path.join(wd, (workerbee+'_'+duty+'_command.bat').replace(os.sep, ''))
    myBat = open(command,'w+')
    myBat.write(f'psexec {workerbee} -c {job}')
    myBat.close()

    return command

def check_client_status(client, colony, dir):
    '''
    TODO Status logging required to avoid conflicting parallel jobs
    1: 
    2: 
    3: ready for robocopy
    4: ready for video compression
    5: ready to import into project
    ...
    '''
    # check status on colony
    status = colony[os.path.normpath(client)]['status']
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

def Robocopy(destination, workerbee, duty, colony):
    '''
    This function creates a robocopy job to send to the workerbee
    '''
    # TODO error here trying to move all from disk, which contains System Volume Information
    # use instead '/MOVE /S /E /R:3 /W:2 /MT:100 /TEE /ETA /V /A-:SH /XD "*\$RECYCLE.BIN" /XD "*\System Volume Information" /XF "metadata*" /XF "*.exe" /XF "*.bat" /XF "*.tmp" /unilog+:%DESTINATION%\RobocopyTransferCalamondin.log'
    source = colony[os.path.normpath(workerbee)]['disk'] + r':'
    logfile = os.path.join(source, 'statuslog.txt')
    job = os.path.join(wd, (workerbee+'_'+duty+'_job.bat').replace(os.sep, ''))
    myBat = open(job,'w+')
    myBat.write(f'''@ echo off
:: set source and destination variables
set SOURCE={source}
set DESTINATION={destination}
:: start robocopy transfer
robocopy %SOURCE% %DESTINATION% /MOVE /E /MT:100 /TEE /ETA /V /A-:SH /XD "D:\$RECYCLE.BIN" /XF "*.tmp"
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

### ENTRY POINT ###
if __name__ == '__main__':
    colony = read_colony('colony.toml')
    beequeen = os.path.normpath(colony['BeeQueen'])
    workerbees = colony['WorkerBees']
    wd = os.path.join(os.getcwd(), 'commands')
    # beequeen = r'\\breadnut.ikn.psy.rub.de'
    # workerbees = [r'\\cardon.ikn.psy.rub.de', r'\\jackfruit.ikn.psy.rub.de']

    # start The BeeHive
    intro(beequeen, workerbees)
    command_list = []
    for workerbee in workerbees:
        try:
            name = colony[os.path.normpath(workerbee)]['name']
            # TODO define app for job (only BINtoAVI for now)
            duties = colony[os.path.normpath(workerbee)]['duty']
            app = colony[os.path.normpath(workerbee)]['app']
            disk = colony[os.path.normpath(workerbee)]['disk'] + '$' # add dollar sign for remote paths
            remote_dir = workerbee + r"\\" + disk # TODO why are network paths so complicated?

            # TODO loop over duties
            for duty in duties:
                print('\nBzzz...') 
                print(f'Running Duty: {duty} on WorkerBee: {name}')

                if duty == 'BINtoAVI':
                    # check status
                    status = check_client_status(workerbee, colony, remote_dir)
                    if status == 1: # ready for BINtoAVI
                        # run BINtoAVI
                        job = BINtoAVI(remote_dir, app, duty, workerbee, framerate = 50)
                        # TODO cleanup
                    else:
                        print(f'Workerbee is not ready for BINtoAVI...status:{status}')
                        job = None

                elif duty == 'Robocopy':
                    # TODO how to run robocopy 
                    # check status
                    status = check_client_status(workerbee, colony, remote_dir)
                    if status == 3: # ready for Robocopy
                        # run Robocopy
                        # todo get destination from colony
                        destination = r'\\yangmei.ikn.psy.rub.de\E\ForagingPlatformsArena_local\DataDump'
                        destination = r'\\Yangmei.ikn.psy.rub.de\E\ForagingPlatformsArena_local\DataDump'
                        job = Robocopy(destination, workerbee, duty, colony)
                    else:
                        print(f'Workerbee is not ready for Robocopy...status:{status}')
                        job = None

                elif duty == 'Compression':
                    if status == 4: # ready for video compression
                        # sort videos by calibration etc
                        # run video compression
                        job = VideoCompression(destination, workerbee, duty, colony)
                        # cleanup
                        
                    else:
                        print(f'Workerbee is not ready for Vdieo Compression...status:{status}')
                        job = None
                else:
                    job = None

                # create BeeQueen command
                command = create_BeeQueen_command(wd, workerbee, duty, job)

                if job is not None:
                    # run command
                    os.startfile(command)
                    print(f'Command executed: {command}')

                    # report progress
                    command_list.append(f'- {duty} on {name}')
                else:
                    command_list.append(f'- {name} was not ready for {duty}')
        except:
            # report progress
            command_list.append(f'- Error on {workerbee}, call the BeeKeeper.')

    end(beequeen, workerbees)

    # send email notification
    config = 'email.toml'
    timestamp = time.strftime("%H:%m:%S", time.localtime())
    command_text = ("\n").join(command_list)
    message = f'''\
Subject: Bzzz - Update from The BeeHive 

###########################################
            Bzzz - Welcome to The BeeHive!
            Check it on GitLab, it's open source.
###########################################

Timestamp: {timestamp}
The BeeQueen just triggered the following commands: 
{command_text}

###########################################
            Bzzz - Thanks for using The BeeHive
            (c) 2022 GuillermoHidalgoGadea.com
###########################################
'''
    send_email_notification(config, message)
