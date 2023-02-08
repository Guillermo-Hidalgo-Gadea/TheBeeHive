import numpy, os
from natsort import ns, natsorted

## Get this from colony config file
sourcedir = r'F:\ForagingPlatformsArena_local2\DataDump'
outputdir = r'F:\ForagingPlatformsArena_local2\Behavior'
projectname = 'ForagingPlatforms'
crf = 12

cam_assignement = { '20323040': 'camA',
                    '20323042': 'camB', 
                    '20323043': 'camC',
                    '20323044': 'camD', 
                    '20323049': 'camE', 
                    '20323052': 'camF'}


def VideoCompression(sourcedir, outputdir, projectname, crf):
    
    ## RUN this on local machine
    # find all videos in source directory
    ext = '.avi'
    video_list = []

    for root, dirs, files in os.walk(sourcedir):
        videos = [os.path.join(root, file) for file in files if ext in file]
        video_list.append(videos)

    flatten = [item for sublist in video_list for item in sublist]
    filenames = list(natsorted(flatten, alg=ns.IGNORECASE))

    # match videos snippets by camera and session
    session = []
    cams = []
    snip = []

    for file in filenames:
        session.append(os.path.basename(os.path.dirname(file)))
        cams.append(os.path.basename(file).split('_')[2])
        snip.append(os.path.basename(file).split('_')[-1].split('-')[0])
    
    session = set(session)
    cams = set(cams)
    snip = set(snip)

    # group files
    grouped = []
    for recording in session:
        for cam in cams:
            snippets = [file for file in filenames if cam in file and recording in file]
            if snippets in grouped:
                pass
            elif bool(snippets): # append only non empty lists
                grouped.append(snippets)
            else:
                pass

    # create matching output files
    concats = []
    
    for snippets in grouped:
        try:
            name = os.path.basename(os.path.dirname(snippets[0]))
            serial = os.path.basename(snippets[0]).split('_')[2]
        except:
            name = 'X_X_X_X'
            serial = None

        # assign camera ID
        if serial:
            cam = cam_assignement[serial]
        else:
            cam = 'camX'
            print(f'Error assigning camera ID for file {name}')
        
        output = [f'h265_crf{crf}_' + name.split('_')[0] + '_' + projectname + '_' + name.split('_')[2] + '_' + cam +'.mp4'] * len(snippets)

        # append or create concatenation dataset
        try:
            concats = numpy.vstack((concats, numpy.column_stack((snippets, output))))
        except:
            concats = numpy.column_stack((snippets, output))

    # loop over output files and create compression job
    for outputfile in numpy.unique(concats[:,1]):
        filenames = concats[concats[:,1]==outputfile][:,0]

        print('#####')
        print(f'Compressing Video {outputfile} from following files:')
        print(filenames)

        # set output directory
        output = os.path.join(outputdir, outputfile)

        # write mylist.txt for ffmpeg
        ffmpegfile = sourcedir + "/ffmpeg_concat_list.txt"
        with open(ffmpegfile, "w+") as textfile:
            for element in filenames:
                _, name = os.path.split(element)
                textfile.write("file " +"'"+ element + "'\n")
            textfile.close()
        
        # create ffmpeg command
        ffmpeg_command = f'ffmpeg -y -f concat -safe 0 -i {ffmpegfile} -an -dn -vcodec libx265 -crf {crf} {output}'
        os.system(ffmpeg_command)
        os.remove(ffmpegfile)

    return

VideoCompression(sourcedir, outputdir, projectname, crf)