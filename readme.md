# gmd2gdlvl+

Converts between .gmd, .gdlvl, and a json dissasembly of level data files.

## Why?

Due to the fact no mainstream converters between these formats seem to be present, I've decided to make a small tool to help me and possibly other people get their stuff converted, while also making something extra for utility.

This, alongside personal use, is why I also decided to include my own folder format to this program: It stores and categorizes a level's information into a human readable format that's extremely easy to programatically modify thanks to it's use of JSON files. The whole gmd to gdlvl thing is probably the more important part though which is why that is just going as a plus in the title

## Present conversion modes

- gmd2gdlvl (E)
  > Converts a gmd file to a gdlvl file.
  >
  > This is probably what most people are going to be using the most as you can convert your 2.208 gmds with this
- gdlvl2gmd (D)
  > Converts a gdlvl file to a gmd file.
  >
  > Useful if you're still playing on 2.208 like I am and want to send level files over.
- gmd2folder (GF)
  > Converts a gmd file to the VicDash78 folder format™
- gdlvl2folder (GL)
  > Converts a gdlvl file to the VicDash78 folder format™
- folder2gmd (FG)
  > Converts a VicDash78 format folder™ file to a gmd file.
- folder2gdlvl (FL)
  > Converts a VicDash78 format folder™ file to a gdlvl file.

## How to use

The downloads come (or should come?) with two versions, a GUI version and a CLI version.

### gmd2gdlvl+gui

If you just want to convert stuff and be done I reccomend the GUI version as it's more intuitive and easier to set up for individual conversions. Admittedly the interface is very ugly but I made it in like an hour okay

Just open the app, set a mode, output and input files, and click the big Convert button in the bottom!

### gmd2gdlvl+cli

For more automated or #advanced usage I've also set up a CLI version for you to use. It's my first time making one of these but I think it's functional?

The syntax is pretty simple: `gmd2gdlvl+cli` `[input]` `[output]` `--[mode]`. You can also attach the `--silent` (`-s`) flag which makes it not reassure you the file has been converted

You can also use a mode's shorthand, which are the big uppercase letters in the conversion modes section (ex. `-FG`). Neat!

## The elusive folder format?

<small>*The rest of this writeup just consists of me yapping about my own folder format so if you aren't interested in that you can just stop reading*</small>

This one typically contains 8 files, 2 of them serving as fallbacks. Uses are as follows:

- levelName.txt
  > Contains the level name.
- levelDesc.txt
  > Contains the level's description (in plain text, for the record)
- levelInfo.json
  > Contains a lot of information that is described outside the level data itself, such as Attempts and Editor Time. Here's what you should know:
  - Song ID
    > Negative values are for main level songs.
  - Time on verification, Time on Best Points, Best Time
    > These are stored or have additional information stored as ticks (1/240th of a second). To account for this, they are rounded to the nearest tick when applicable.
- levelDetails(.json/.txt)
  > The JSON file is prioritized, the plain text file only being used if the previous is missing. Needs levelObjects to be part of conversion.
  >
  > Contains all of the level details that are stored inside of the level data, such as starting speed and default colors for the level. Encoded as a dictionary in JSON.
- levelObjects(.json/.txt)
  > The JSON file is prioritized, the plain text file only being used if the previous is missing. Needs levelDetails to be part of conversion.
  >
  > Contains all of the object data in the level. Encoded as a list of dictionaries in JSON.
- levelStartpos.json
  > Needs levelDetails and levelObjects to be part of conversion.
  >
  > Contains information about all Start Positions the level. Encoded as a list of dictionaries that also addtionally have keys from levelDetails. Notably, the object ID key (1) is ommited as it's always 31.
- levelSong.txt
  > Used as fallback if levelInfo doesn't exist.
  >
  > Not used in the program anymore but is still here because I forgot to remove it. Has the same functionality as Song ID in levelInfo.
