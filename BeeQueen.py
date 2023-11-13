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
    # initialize environment
    timestamp = time.strftime("%H:%M:%S", time.localtime())
    cfg = os.path.join(os.path.dirname(os.path.realpath(__file__)), 'colony.toml')
    wd = os.path.join(os.path.dirname(os.path.realpath(__file__)), 'commands')
    clean(wd)
    command_list = []

    # read colony configuration
    colony = read_colony(cfg)
    beequeen = os.path.normpath(colony['BeeQueen'])
    workerbees = colony['WorkerBees']

    # start the BeeHive
    intro(beequeen, workerbees)
    emailflag = False

    # loop over workerbees and assign jobs
    for workerbee in workerbees:
        print(workerbee)
        try:
            name = colony[os.path.normpath(workerbee)]['name']
            status = check_client_status(workerbee, colony)

            ## prepare the upcoming jobs
            exec(colony['Duties'][status])
            job = [os.path.join(wd,job) for job in os.listdir(wd) if '_job' in job if name in job][0]
            
            ## run the command
            command = create_BeeQueen_command(wd, workerbee, job)
            if job is not None:
                os.startfile(command)
                print(f'Command executed: {command}')
                command_list.append(f"- {command}")
                emailflag=True
            else:
                print('job was NONE')
                command_list.append(f"- {workerbee} in idle")

        except:
            command_list.append(f'- Error accessing {workerbee}.')
            emailflag = False

    # send email notification
    if emailflag:
        config = os.path.join(os.path.dirname(os.path.realpath(__file__)),'email.toml')
        send_email_notification(config, command_list, timestamp)
    else:
        pass
    
    ## report progress
    end(beequeen, workerbees)

    return


#### ENTRY POINT

if __name__ == '__main__':
    main()