from playwright.sync_api import sync_playwright
from pathlib import Path
import os, subprocess, tempfile, shutil
root=Path(__file__).resolve().parents[1]
tmp=tempfile.TemporaryDirectory()
fixture=str(Path(tmp.name)/'sample.webm')
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','lavfi','-i','color=c=blue:s=320x180:r=25','-t','6','-c:v','libvpx','-pix_fmt','yuv420p',fixture],check=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or shutil.which('chromium') or None,headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
    page=b.new_page(accept_downloads=True,viewport={'width':1200,'height':900})
    errors=[]; network=[]; page.on('pageerror',lambda e:errors.append(str(e))); page.on('request',lambda r:network.append(r.url) if r.url.startswith(('http:','https:')) else None)
    page.on('dialog',lambda d:d.accept())
    page.set_content((root/'index.html').read_text());page.wait_for_selector('#count');
    assert page.locator('#count').inner_text()=='0'
    # Functions directly plus UI
    assert page.evaluate("parseTime('00:01:02,345')") == 62345
    assert page.evaluate("parseTime('00:61:00.000')") is None
    assert page.evaluate("parseTime('01:02.345',true)")==62345
    assert page.evaluate("formatTime(360000001,',')")=='100:00:00,001'
    page.locator('#sample').click();assert page.locator('#count').inner_text()=='3'
    page.locator('#offset').fill('0.5');page.locator('#shift').click();assert page.locator('#rows tr').first.locator('td').nth(1).inner_text()=='00:00:00.500'
    page.locator('#offset').fill('-1');page.locator('#shift').click();assert page.locator('#status').get_attribute('class').endswith('error');assert page.locator('#rows tr').first.locator('td').nth(1).inner_text()=='00:00:00.500'
    page.locator('#undo').click();assert page.locator('#rows tr').first.locator('td').nth(1).inner_text()=='00:00:00.000'
    page.locator('#rows tr').first.locator('button').click();page.locator('#cueText').fill('테스트\n두 번째 줄');page.locator('#end').fill('00:00:04.000');page.locator('#saveCue').click();assert int(page.locator('#warnings').inner_text())>=2
    page.locator('#filter').fill('테스트');assert page.locator('#rows tr').count()==1;page.locator('#filter').fill('')
    with page.expect_download() as d:page.locator('#saveSrt').click()
    out=Path(d.value.path()).read_text();assert '00:00:00,000 --> 00:00:04,000\n테스트\n두 번째 줄' in out
    with page.expect_download() as d:page.locator('#saveVtt').click()
    vtt=Path(d.value.path()).read_text();assert vtt.startswith('WEBVTT\n\n') and '00:00:04.000' in vtt
    page.locator('#subtitleFile').set_input_files({'name':'roundtrip.vtt','mimeType':'text/vtt','buffer':vtt.encode()});page.wait_for_function("() => document.getElementById('sourceName').textContent==='roundtrip.vtt'");assert page.locator('#count').inner_text()=='3'
    raw='\ufeff1\r\n00:00:01,000 --> 00:00:02,500\r\nFirst\r\n\r\n2\r\n00:00:03,000 --> 00:00:05,000\r\nSecond\r\n'
    page.locator('#subtitleFile').set_input_files({'name':'test.srt','mimeType':'application/x-subrip','buffer':raw.encode()});page.wait_for_function("() => document.getElementById('sourceName').textContent==='test.srt'");assert page.locator('#count').inner_text()=='2'
    page.locator('#videoFile').set_input_files(fixture);page.wait_for_function("() => document.getElementById('video').readyState>=1")
    page.evaluate("document.getElementById('video').currentTime=1.5");page.wait_for_function("() => document.getElementById('overlay').textContent==='First'");
    page.locator('#rows tr').first.locator('button').click();page.locator('#setStart').click();assert page.locator('#start').input_value()=='00:00:01.500'
    page.locator('#cancel').click();page.locator('#removeVideo').click();assert page.locator('#overlay').inner_text()==''
    meta='WEBVTT\n\nNOTE comment\nignore this\n\ncue-id\n00:01.000 --> 00:02.000 align:start\nHello\n'
    page.locator('#subtitleFile').set_input_files({'name':'meta.vtt','mimeType':'text/vtt','buffer':meta.encode()});page.wait_for_function("() => document.getElementById('sourceName').textContent==='meta.vtt'");assert page.locator('#count').inner_text()=='1';assert '식별자' in page.locator('#status').inner_text()
    page.locator('#subtitleFile').set_input_files({'name':'bad.srt','mimeType':'text/plain','buffer':b'1\n00:00:99,000 --> 00:00:02,000\nBad'});page.wait_for_function("() => document.getElementById('status').classList.contains('error')");assert page.locator('#count').inner_text()=='1'
    page.locator('#language').select_option('en');assert page.locator('h1').inner_text()=='Subtitle editing studio';page.locator('#add').click();assert page.locator('#count').inner_text()=='2';page.locator('#delete').click();assert page.locator('#count').inner_text()=='1';
    page.locator('#sample').click();page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert not errors,errors;assert not network,network
    b.close();print('PASS: real Chromium UI, SRT/VTT imports/exports, timing, undo, overlap, search, edit/delete, video preview, language, mobile overflow, no HTTP requests')
