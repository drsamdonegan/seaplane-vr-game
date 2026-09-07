"""Disable SteamVR Motion Smoothing with a saved, reversible settings receipt."""
import argparse
import datetime
import json
from pathlib import Path

import openvr


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['disable', 'restore'])
    parser.add_argument('--receipt', type=Path, required=True)
    parser.add_argument('--settings-file', type=Path,
                        default=Path('C:/Program Files (x86)/Steam/config/steamvr.vrsettings'))
    args = parser.parse_args()
    if args.action == 'disable' and args.receipt.exists():
        parser.error('receipt already exists; preserving original settings')
    openvr.init(openvr.VRApplication_Background)
    try:
        settings = openvr.VRSettings()
        if args.action == 'disable':
            disk = json.loads(args.settings_file.read_text(encoding='utf-8'))
            section = disk.get('steamvr', {})
            receipt = dict(timestamp_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                           section='steamvr', key='motionSmoothing',
                           effective_before=bool(settings.getBool('steamvr', 'motionSmoothing')),
                           had_user_override='motionSmoothing' in section,
                           user_override=section.get('motionSmoothing'))
            args.receipt.parent.mkdir(parents=True, exist_ok=True)
            args.receipt.write_text(json.dumps(receipt, indent=2), encoding='utf-8')
            settings.setBool('steamvr', 'motionSmoothing', False)
            if settings.getBool('steamvr', 'motionSmoothing'):
                raise RuntimeError('Motion Smoothing setting did not change')
        else:
            receipt = json.loads(args.receipt.read_text(encoding='utf-8'))
            if receipt.get('section') != 'steamvr' or receipt.get('key') != 'motionSmoothing':
                raise ValueError('Unexpected setting receipt')
            if receipt['had_user_override']:
                settings.setBool('steamvr', 'motionSmoothing', bool(receipt['user_override']))
            else:
                settings.removeKeyInSection('steamvr', 'motionSmoothing')
            if bool(settings.getBool('steamvr', 'motionSmoothing')) != receipt['effective_before']:
                raise RuntimeError('Restored setting differs from original effective value')
        print(json.dumps({'motion_smoothing': bool(settings.getBool('steamvr', 'motionSmoothing'))}))
    finally:
        openvr.shutdown()


if __name__ == '__main__':
    main()
