# TheBeeHive
 A python toolkit for remote control of a Windows PC-cluster for distributed computing.

### Problem 

The actual video processing pipeline with syncFLIR, VideoPy, Anipose and Deeplabcut is really, really(!) slow. There is no easy way around distributing the tasks among multiple PCs to speed up the process, assigning and coordinating different joby on different computers (but see JARVIS with GPU online compression). The problem is, that these jobs, although parallel, need to be synchronized between computers to ensure smooth transitions and data save transfer.

### Solution

Distributed network of workerbees (windows PCs) with pre-defined duties is ruled and synchronized remotely by the BeeQueen. 

#### Steps

1. BeeQueen checks availabilities and duties
2. BeeQueen prepares instructions, jobs and commands for any given duty
3. WorkerBees execute command and report back when finished
4. BeeQueen reports status and triggers step 1

A BeeQueens command may look like this: `psexec \\WorkerBee -c Job.bat`   
Which triggers a Job that may look like this: `BINtoAVI.exe < instructions.txt`  
Which calls instructions such as: list of files to compress, convert etc.

#### Software required

- robocopy
- [PsExec](https://www.itprotoday.com/windows-server/psexec-explainer-mark-russinovich)
- syncFLIR (BINtoAVI)
- ffmpeg
- custom robocopy scripts
- VideoBatchCompression

#### Pipeline Configuration

see notes, How to deal with hardcoded parameters? Pipeline and duties should be pre-defined

### Open ToDos
- proper function documentation
- remove parameter redundancy and methodological divergence
- add override_status function
- check current status pipeline for wait/go after multiple robocopy
- cehck existing conversion files
- remove snippets after compression
- consider running Videocompression over bat instead of compiled python