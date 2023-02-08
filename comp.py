##########################################################################################
#                                       TheBeeHive
# A python toolkit for remote control of a Windows PC-cluster for distributed computing
#                           (C) 2023 GuillermoHidalgoGadea.com
##########################################################################################

# import modules
import os, time

# import functions
from toolbox.functions import *

def main():

    timestamp = time.strftime("%H:%m:%S", time.localtime())
    # read colony structure
    cfg = os.path.join(os.path.dirname(os.path.realpath(__file__)), 'colony.toml')
    colony = read_colony(cfg)
    beequeen = os.path.normpath(colony['BeeQueen'])
    workerbees = colony['WorkerBees']
    wd = os.path.join(os.path.dirname(os.path.realpath(__file__)), 'commands')
    d = colony['Duties'] # TODO how to work with non hardcoded tasks?
    command_list = []

    # read other settings

    # start the BeeHive
    intro(beequeen, workerbees)
    
    # loop over all workerbee and overwrite status
    # TODO

    # loop over all workerbees and run task
    for workerbee in workerbees:
        try:
            name = colony[os.path.normpath(workerbee)]['name']
            duties = colony[os.path.normpath(workerbee)]['duty']  
            status = check_client_status(workerbee, colony)

            ## choose the upcoming duty
            for duty in duties:
                print(f'\nBzzz...\nRunning Duty: {duty} on WorkerBee: {name}')

                if duty =='BINtoAVI':
                    if  status == 1:
                        job = BINtoAVI(wd, workerbee, colony)
                    else:
                        print(f'Workerbee is not ready for {duty}...')
                        job = None
                    
                elif duty =='Robocopy':
                    if status == 3:
                        job = Robocopy(wd, workerbee, colony)
                    else:
                        print(f'Workerbee is not ready for {duty}...')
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

                print(job)

                ## create BeeQueen command
                command = create_BeeQueen_command(wd, workerbee, duty, job)
                print(command)

                if job is not None:
                    # run command
                    os.startfile(command)
                    print(f'Command executed: {command}')

                    # report progress
                    command_list.append(f'- {duty} on {name}')
                else:
                    command_list.append(f'- {name} was not ready for {duty}')
                    
        except:
            ## report progress
            command_list.append(f'- Error on {workerbee}, call the BeeKeeper.')

    end(beequeen, workerbees)

    # send email notification
    config = os.path.join(os.path.dirname(os.path.realpath(__file__)),'email.toml')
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

    return


#### ENTRY POINT

if __name__ == '__main__':
    main()