import typing, os, argparse, sys
import convertLib as cl

if len(sys.argv) <= 1:
    print("Also usable as a standard CLI. Append the usual -h to the end for help\n")
    while True:
        modeText = "Mode? (" + ", ".join([f"{k}:{v[0]}" for k,v in cl.conversionInfo.items()]) + ") "
        inputMode = input(modeText).strip().upper()
        while not inputMode in cl.conversionInfo.keys(): inputMode = input(modeText).strip().upper()
        
        inputFile = input("File to convert (no extension): ").strip()
        while not os.path.exists(f"{inputFile}{cl.conversionInfo[inputMode][2]}"): inputFile = input("File to convert (no extension): ").strip()
        
        outputFile = input("File to output (no extension): ").strip()
        
        convFunction,inputExt,outputExt = typing.cast(typing.Callable,cl.conversionInfo[inputMode][1]),cl.conversionInfo[inputMode][2],cl.conversionInfo[inputMode][3]
        convFunction(f"{inputFile}{inputExt}",f"{outputFile}{outputExt}")
        print(f"{inputFile}{inputExt} converted to {outputFile}{outputExt}.\n")
else:
    argParser = argparse.ArgumentParser(prog="gmd2gdlvl+",description="Converts between .gmd, .gdlvl, and a json dissasembly of level data files",epilog="by VicDash78",exit_on_error=False)
    argParser.add_argument("input", help="the path to the input file")
    argParser.add_argument("output", help="the path to the output file")
    containergroup = argParser.add_argument_group("mode flags")
    group = containergroup.add_mutually_exclusive_group(required=True)
    for k,v in cl.conversionInfo.items():
        group.add_argument(f"-{k}", f"--{typing.cast(str,v[0])}", action="store_true", help=f"conversion mode {typing.cast(str,v[0])}")
    argParser.add_argument("-s", "--silent", action="store_true", help="disable console output")
    
    args = argParser.parse_args()
    
    for k,v in cl.conversionInfo.items():
        if args.__getattribute__(typing.cast(str,v[0])) == True:
            convFunction = typing.cast(typing.Callable,cl.conversionInfo[k][1])
            convFunction(f"{args.input}",f"{args.output}")
            if not args.silent: print(f"{args.input} converted to {args.output}.")
            break