"""Render a 150-second captioned replay from actual verification data, not a fabricated live recording."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import textwrap
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]


def main():
    ffmpeg=shutil.which('ffmpeg')
    if not ffmpeg:raise SystemExit('Install official ffmpeg or put it on PATH (optional video tool only)')
    record=json.loads((ROOT/'samples/engineering-verification.json').read_text(encoding='utf-8'))
    cases=record['results']
    citations=json.loads((ROOT/'samples/engineering/demo/citations.json').read_text(encoding='utf-8'))
    citation=next(c for c in citations if c['step_id']=='C02-S2')
    review=json.loads((ROOT/'samples/engineering/policy-gap/review.json').read_text(encoding='utf-8'))
    live_path=ROOT/'samples/live-verification.json'
    live=json.loads(live_path.read_text(encoding='utf-8')) if live_path.exists() else {}
    live_note=('Live '+live.get('model','provider')+' verified: generation and deterministic audit passed. Human semantic/college approval pending.'
               if live.get('generation_verified') and live.get('review_verified') else 'Successful live generation/audit is not yet verified. Human semantic/college approval pending.')
    scenes=[
        ('Architecture and boundaries', ['Synthetic Engineering College SOP authoring','Seven dependency-ordered chapters','Filter and retrieve -> budgeted writer -> checkpoint -> audit -> human review',
          'No patient advice, clinical triage, outreach or operational approval.','Codex-generated implementation; actual redacted transcript included; candidate review pending.']),
        ('Run the deterministic mock', [cases[2]['command'],cases[2]['stdout'].strip(),
          'Open sop.md, citations.json, review.json and checkpoint.json.','Exit 0 is review readiness, never institutional authorization.']),
        ('Trace one material claim', [cases[3]['command'],'Step '+citation['step_id'],'Source '+citation['source_id'],
          'Title: '+citation['title'],'Issuer: '+citation['issuer'],'Version: '+citation['version'],'Locator: '+citation['locator'],
          citation['url'],'Exact source support and local applicability still require human review.']),
        ('Checkpoint, resume and targeted repair', [item for c in cases[4:8] for item in [c['command'],c['stdout'].strip()]]+
          ['Accepted handoffs survive interruption. C06 repair includes dependent C07; unrelated attempts stay intact.']),
        ('High score cannot override missing policy', [cases[8]['command'],cases[8]['stdout'].strip(),
          *review['issues'],'No review_bundle.md is released for this blocked case.']),
        ('Tests and honest limitations', [cases[1]['command'],*cases[1]['stderr'].strip().splitlines()[-5:],
          'Fault tests: JSON, placeholders, weak evidence, source conflict/scope/injection, timeout, resume, isolated audit failure, continuation, contradiction and publication gate.',
          live_note])]
    destination=ROOT/'dist'/'demo-frames';destination.mkdir(parents=True,exist_ok=True)
    try:font=ImageFont.truetype(str(Path(os.getenv('WINDIR','C:/Windows'))/'Fonts/consola.ttf'),19)
    except OSError:
        try:font=ImageFont.truetype('DejaVuSansMono.ttf',19)
        except OSError:font=ImageFont.load_default()
    for i,(title,lines) in enumerate(scenes):
        image=Image.new('RGB',(1280,720),'#0c1424');draw=ImageDraw.Draw(image)
        draw.text((38,24),f'{i+1}/6  {title}',fill='#68d5ff',font=font)
        y=78
        for line in lines:
            for fragment in textwrap.wrap(str(line),width=100) or ['']:
                if y>638:break
                draw.text((38,y),fragment,fill='#e5e9f2',font=font);y+=24
            y+=9
        draw.text((38,680),'Captioned replay of actual verification | Review-only prototype | 25 seconds per scene',fill='#91a0b8',font=font)
        image.save(destination/f'{i:02d}.png')
    subprocess.run([ffmpeg,'-hide_banner','-loglevel','error','-y','-framerate','1/25','-i',str(destination/'%02d.png'),
                    '-t','150','-c:v','libx264','-preset','ultrafast','-r','10','-pix_fmt','yuv420p','-movflags','+faststart',
                    str(ROOT/'dist'/'assessment-demo.mp4')],check=True)
    print('Created dist/assessment-demo.mp4: 150-second captioned replay, no fabricated live narration.')


if __name__=='__main__':main()
