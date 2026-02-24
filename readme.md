# Code Artwork
### Disclaimer 
*I found the DOOM artwork [here](https://github.com/chocolatiers/doom-cover-art). Oh, and this is all AI Generated. I am ashamed*

This is a stupid little tool to take the source code of a game and and put it in a poster size art peice. The inital configuration is set up for the origianl doom [source](https://github.com/id-Software/DOOM) code. I have included a file called `doom.c` that has all of the code minified into one line. Open at your own risk lol. Other files such as `filescan.py` does the minifying and again, it is set up with the DOOM source in mind. `poster.py` does the whole posterfying. I also am including an example poster. unfotunately I cant confirm if the whole source code is one there but I think it looks cool. 

### How To Run
Set up a python virtual environment. install the dependancies with pip. Then run
```sh
python poster.py --code doom.c --image doom_artwork.png --output poster.png --dpi 300
```

*note:* a dpi of 300 is pretty detailed and might take longer. use 100-150 for faster previews.