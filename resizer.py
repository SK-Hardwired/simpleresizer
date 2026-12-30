# -*- coding: utf-8 -*-
"""Simple batch JPEG resizer with EXIF preservation.

Usage: resizer.py <image_folder> <scale_percent> [--quality 85]

Resized copies are written to <image_folder>/Resized/. EXIF is preserved
when the source JPEG has it. See README.md for details.
"""
import argparse
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from PIL import Image


def lower_priority():
    """Lower current process priority (Windows only, harmless elsewhere)."""
    try:
        import psutil
        if os.name == 'nt':
            psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    except Exception:
        pass


def resizer(cur_file, outdir, scale, quality, counter, lock):
    """Resize one image; returns (cur_file, error_or_None)."""
    try:
        with Image.open(cur_file) as image:
            (width, height) = (max(1, int(image.width * scale / 100)),
                               max(1, int(image.height * scale / 100)))
            if scale < 100:
                output = image.resize((width, height), resample=Image.Resampling.BICUBIC)
            else:
                output = image.resize((width, height), resample=Image.Resampling.LANCZOS)
            wfile = outdir / cur_file.name
            save_kwargs = {'quality': quality}
            exif = image.info.get('exif')
            if exif:
                save_kwargs['exif'] = exif
            output.save(wfile, 'JPEG', **save_kwargs)
        with lock:
            counter[0] += 1
            sys.stdout.write('\rProcessed ' + str(counter[0]) + ' of ' + str(counter[1]))
            sys.stdout.flush()
        return cur_file, None
    except Exception as e:  # report instead of silently losing the file
        return cur_file, '{}: {}'.format(type(e).__name__, e)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description='Ultra-fast batch JPEG resizer with EXIF preserved',
    )
    parser.add_argument('infolder', help='Path to source folder')
    parser.add_argument('s', type=int, help='Scale factor (percent). Only keep aspect ratio')
    parser.add_argument('--quality', type=int, default=85, help='JPEG quality 1-95 (default: 85)')
    args = parser.parse_args(argv)

    lower_priority()

    folder = Path(args.infolder)
    scale = args.s

    if not folder.is_dir():
        print('Source folder not found: ' + str(folder))
        sys.exit(1)
    if scale <= 0:
        print('Wrong scaling factor entered. It must be > 0 (percent)')
        sys.exit(1)
    if not 1 <= args.quality <= 95:
        print('Wrong JPEG quality entered. It must be 1-95')
        sys.exit(1)

    flist = sorted(p for p in folder.iterdir()
                   if p.is_file() and p.suffix.lower() in ('.jpg', '.jpeg'))
    if len(flist) == 0:
        print('No JPEG images in source folder. Exiting')
        sys.exit(1)

    fsize = sum(p.stat().st_size for p in flist)

    outdir = folder / 'Resized'
    outdir.mkdir(exist_ok=True)

    print('Files to be processed:', len(flist))
    print('Total files size to be processed:', round(fsize / 1024 / 1024, 3), 'MB')
    print('Writting resized images to: ', outdir)
    workers = max(1, min(os.cpu_count() or 1, 8))
    print('Trying to use', workers, 'threads.')
    print('Press CTRL+C as EMERGENCY BRAKE')

    lock = threading.Lock()
    counter = [0, len(flist)]  # [done, total]
    failed = []
    start = time.time()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(resizer, p, outdir, scale, args.quality, counter, lock)
                   for p in flist]
        for fut in as_completed(futures):
            cur_file, err = fut.result()
            if err:
                failed.append((cur_file, err))
    end = time.time()

    print('\nExecuted in: ' + str(round(end - start, 3)) + 's')
    print('Files processed: ' + str(counter[0]) + ' of ' + str(len(flist))
          + ' Average per file: ' + str(round((end - start) / len(flist), 3)) + 's')
    print('Average data processing speed (source):', round(fsize / 1024 / 1024 / max(end - start, 1e-9), 3), 'MB/sec')
    if failed:
        print('Failed files: ' + str(len(failed)))
        for cur_file, err in failed:
            print('  ' + str(cur_file) + ' — ' + err)
        sys.exit(1)
    sys.exit(0)


if __name__ == '__main__':
    main()
