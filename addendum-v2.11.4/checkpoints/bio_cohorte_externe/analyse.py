#!/usr/bin/env python3
"""Cohorte externe Siena vs score CHB-MIT figé. Protocole: PROTOCOLE_GELE.md
SHA-256 2fda5bf7b1522a340cca78e730d69a02a8c220e2bf1f0219fde9fc0b1b15ca09
gelé avant téléchargement/résultats externes. Aucun réglage sur l'externe.
Usage: python3 analyse.py [--headers-only]
Télécharge par plages d'octets (HTTP Range) l'en-tête EDF puis le segment
[onset-600, fin dernière fenêtre event) de l'événement sélectionné par sujet.
Les segments bruts .partial sont supprimés après extraction (hash/URL/plage
conservés dans telechargements.csv) sauf si --keep-raw.
"""
import os, re, sys, json, hashlib, math, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(ROOT, 'data_raw')
BASE = 'https://physionet.org/files/siena-scalp-eeg/1.0.0'
SUBJECTS = ['PN00','PN01','PN03','PN05','PN06','PN07','PN09','PN10','PN11',
            'PN12','PN13','PN14','PN16','PN17']
FEATS = ['log_rms','log_line_length','spectral_entropy','band_ratio',
         'hjorth_mobility','zero_cross_rate']
# Calibration figée (protocole gelé; réapprise CHB-MIT calibration seulement)
MU = np.array([3.6925367703141045,2.289958025605041,0.73563942894309,
               0.31214343903825426,0.4123956237846616,0.13969068717017133])
SD = np.array([0.868953130345664,1.1702303973747,0.07557610703001577,
               0.1400204748333123,0.33782938696962106,0.12342240572422031])
W = np.array([0.9968879083349544,0.8693427911888914,-0.24592735536264476,
              0.5098962272212396,-0.7630923515795355,-1.0323304565773426])
B = -2.7315164590837444
THR = 0.15761421083525284  # Youden calibration CHB-MIT

downloads = []
def sha(b): return hashlib.sha256(b).hexdigest()
def fetch_range(url, start, end, kind, subject, fname):
    """GET Range start-end inclusif; retourne bytes; journalise hash."""
    # PhysioNet tronque les grosses réponses (~18,6 Mo constaté): découper
    # en sous-plages de 4 Mio, concaténer, journaliser chaque sous-plage.
    if end - start + 1 > 4 * 1024 * 1024:
        parts = []
        pos = start
        while pos <= end:
            chunk_end = min(end, pos + 4 * 1024 * 1024 - 1)
            parts.append(fetch_range(url, pos, chunk_end, kind + '_chunk', subject, fname))
            pos = chunk_end + 1
        data = b''.join(parts)
        downloads.append(dict(subject=subject, file=fname, kind=kind + '_assemble',
                              url=url, range_start=start, range_end=end,
                              bytes=len(data), http_code=206, sha256=sha(data),
                              tentatives=len(parts)))
        return data
    import time
    last = None
    for attempt in range(1, 7):
        try:
            req = urllib.request.Request(url, headers={'Range': f'bytes={start}-{end}'})
            with urllib.request.urlopen(req, timeout=300) as r:
                data = r.read(); code = r.status
            assert len(data) == end - start + 1, (url, len(data), end-start+1, code)
            downloads.append(dict(subject=subject, file=fname, kind=kind, url=url,
                                  range_start=start, range_end=end, bytes=len(data),
                                  http_code=code, sha256=sha(data), tentatives=attempt))
            return data
        except Exception as e:  # coupure réseau: retenter la même plage, rien d'autre
            last = e; time.sleep(2 * attempt)
    raise last

def parse_time(s):
    s = s.strip().replace(' ', '')
    m = re.match(r'^(\d{1,2})[.:](\d{2})[.:](\d{2})$', s)
    if not m: return None
    h, mi, se = map(int, m.groups())
    return h*3600 + mi*60 + se

def parse_list(subject):
    """Parse Seizures-list-PNxx.txt -> (canaux officiels, événements)."""
    txt = open(os.path.join(RAW, f'Seizures-list-{subject}.txt'),
               encoding='utf-8', errors='ignore').read()
    chans = []
    for m in re.finditer(r'Channel\s+(\d+)\s*:\s*([^\n\r]+)', txt):
        chans.append((int(m.group(1)), m.group(2).strip()))
    events = []
    # Blocs par 'Seizure n'; un en-tête fichier/registration peut précéder (PN01)
    parts = re.split(r'Seizure\s+n\s*', txt)
    # registration/file hérités du préambule si présents avant 1re crise
    cur_file = cur_reg_start = cur_reg_end = None
    pre = parts[0]
    m = re.search(r'File name:\s*(\S+)', pre)
    if m: cur_file = m.group(1)
    m = re.search(r'Registration start time:\s*([0-9.: ]+)', pre)
    if m: cur_reg_start = parse_time(m.group(1))
    m = re.search(r'Registration end time:\s*([0-9.: ]+)', pre)
    if m: cur_reg_end = parse_time(m.group(1))
    for i, part in enumerate(parts[1:], 1):
        m = re.search(r'File name:\s*(\S+)', part)
        if m: cur_file = m.group(1)
        m = re.search(r'Registration start time:\s*([0-9.: ]+)', part)
        if m: cur_reg_start = parse_time(m.group(1))
        m = re.search(r'Registration end time:\s*([0-9.: ]+)', part)
        if m: cur_reg_end = parse_time(m.group(1))
        m = re.search(r'(?:Seizure start time|Start time):\s*([0-9.:]+)', part)
        sz_start = parse_time(m.group(1)) if m else None
        m = re.search(r'(?:Seizure end time|End time):\s*([0-9.:]+)', part)
        sz_end = parse_time(m.group(1)) if m else None
        onset = dur = reg_dur = None
        if None not in (sz_start, cur_reg_start):
            onset = (sz_start - cur_reg_start) % 86400
        if None not in (sz_start, sz_end):
            dur = (sz_end - sz_start) % 86400
        if None not in (cur_reg_start, cur_reg_end):
            reg_dur = (cur_reg_end - cur_reg_start) % 86400
        events.append(dict(subject=subject, rang_liste=i, file_liste=cur_file,
                           reg_start_s=cur_reg_start, reg_dur_s=reg_dur,
                           onset_s=onset, end_s=(onset+dur if None not in (onset, dur) else None),
                           duration_s=dur))
    return chans, events

def map_file(subject, fname, records):
    """Correspondance technique nom liste -> RECORDS (typos source nommées)."""
    cands = [r for r in records if r.startswith(subject + '/')]
    names = [r.split('/')[1] for r in cands]
    if fname in names: return fname, ''
    fixed = fname.replace('PNO', 'PN0') if fname else fname
    if fixed in names: return fixed, f'typo liste {fname} -> {fixed}'
    if len(names) == 1:
        return names[0], f'nom liste {fname} absent de RECORDS; seul fichier du sujet {names[0]}'
    return None, f'nom liste {fname} introuvable dans RECORDS {names}'

def parse_edf_header(data):
    hb = int(data[184:192]); ns = int(data[252:256])
    nrec = int(data[236:244]); recdur = float(data[244:252])
    starttime = data[176:184].decode(errors='ignore').strip()
    labels = [data[256+i*16:256+(i+1)*16].decode(errors='ignore').strip()
              for i in range(ns)]
    def fields(width, skip):
        o = 256 + ns*skip
        return [data[o+i*width:o+(i+1)*width].decode(errors='ignore').strip()
                for i in range(ns)]
    physmin = np.array(fields(8, 104), float); physmax = np.array(fields(8, 112), float)
    digmin = np.array(fields(8, 120), float); digmax = np.array(fields(8, 128), float)
    physdim = fields(8, 96)
    off = 256 + 216*ns
    spr = np.array([int(data[off+i*8:off+(i+1)*8]) for i in range(ns)])
    return dict(header_bytes=hb, ns=ns, nrecords=nrec, recdur=recdur,
                starttime=starttime, labels=labels, physmin=physmin,
                physmax=physmax, digmin=digmin, digmax=digmax,
                physdim=physdim, spr=spr)

def auc(y, s):
    y = np.asarray(y); s = np.asarray(s, float)
    pos, neg = s[y == 1], s[y == 0]
    if len(pos) == 0 or len(neg) == 0: return float('nan')
    return float((np.sum(pos[:, None] > neg[None, :]) +
                  0.5*np.sum(pos[:, None] == neg[None, :])) / (len(pos)*len(neg)))

def main():
    headers_only = '--headers-only' in sys.argv
    keep_raw = '--keep-raw' in sys.argv
    records = [l.strip() for l in open(os.path.join(RAW, 'RECORDS')) if l.strip()]
    all_events, selected = [], []
    for subj in SUBJECTS:
        chans, events = parse_list(subj)
        eeg_official = [(n, l) for n, l in chans
                        if not any(k in l.upper() for k in ['EKG', 'ECG'])]
        chosen = None
        for ev in events:
            fname, note = map_file(subj, ev['file_liste'], records)
            ev['file'] = fname; ev['note_fichier'] = note
            reasons = []
            if ev['onset_s'] is None or ev['duration_s'] is None:
                reasons.append('temps illisible')
            else:
                if ev['onset_s'] < 600: reasons.append('onset<600s')
                if ev['duration_s'] < 20: reasons.append('durée<20s')
                if ev['duration_s'] > 3600: reasons.append('durée>3600s anomalie source')
                if ev['reg_dur_s'] is not None and ev['end_s'] > ev['reg_dur_s']:
                    reasons.append('fin après fin enregistrement (anomalie source)')
            if fname is None: reasons.append('fichier introuvable')
            ev['eligible'] = len(reasons) == 0
            ev['raison_ineligibilite'] = '; '.join(reasons)
            ev['selected'] = False
            ev['canaux_officiels_eeg'] = ';'.join(f'{n}:{l}' for n, l in eeg_official)
            if chosen is None and ev['eligible']:
                chosen = ev; ev['selected'] = True
            all_events.append(ev)
        if chosen is not None:
            selected.append((subj, eeg_official, chosen))
        else:
            print(f'{subj}: aucun événement éligible (exclusion technique)')
    evdf = pd.DataFrame(all_events)
    print(evdf[['subject','rang_liste','file','onset_s','duration_s','eligible','selected']].to_string())
    print(f'sujets sélectionnés: {len(selected)}/{len(SUBJECTS)}')
    if headers_only or True:
        # En-têtes EDF des fichiers sélectionnés (plage 0-32767)
        def get_header(item):
            subj, eeg_off, ev = item
            url = f"{BASE}/{subj}/{ev['file']}"
            data = fetch_range(url, 0, 32767, 'edf_header_0_32767', subj, ev['file'])
            hdr = parse_edf_header(data[:int(data[184:192])])
            return subj, eeg_off, ev, hdr, data
        with ThreadPoolExecutor(max_workers=4) as ex:
            heads = list(ex.map(get_header, selected))
        for subj, eeg_off, ev, hdr, _ in heads:
            eeg_edf = [(i+1, l) for i, l in enumerate(hdr['labels'])
                       if l.upper().startswith('EEG')]
            print(f"{subj} {ev['file']} ns={hdr['ns']} hb={hdr['header_bytes']} "
                  f"nrec={hdr['nrecords']} recdur={hdr['recdur']} spr={sorted(set(hdr['spr'].tolist()))} "
                  f"start={hdr['starttime']} reg_start_s={ev['reg_start_s']} "
                  f"EEG_EDF={len(eeg_edf)} EEG_officiel={len(eeg_off)}")
            print('  EDF labels:', hdr['labels'])
            print('  officiel EEG:', eeg_off)
        if headers_only:
            pd.DataFrame(downloads).to_csv(os.path.join(ROOT, 'telechargements_headers.csv'), index=False)
            evdf.to_csv(os.path.join(ROOT, 'evenements_externes.csv'), index=False)
            return
    # Segments + traits
    rows, exclusions = [], []
    def process(item):
        subj, eeg_off, ev, hdr, _ = item
        url = f"{BASE}/{subj}/{ev['file']}"
        # Canaux: positions officielles EEG présentes dans EDF et étiquetées EEG,
        # hors dummy/plage nulle (protocole + instruction source: ignorer le reste)
        # Sélection par ÉTIQUETTE (les numéros officiels ne correspondent pas
        # toujours aux positions EDF, vérifié sur en-têtes avant scores):
        # canal EDF 'EEG X' gardé si X dans la liste officielle EEG du sujet
        # ('1' officiel = O1 tronqué, position 5 entre P3 et F7).
        official = set()
        for n, lab in eeg_off:
            official.add('O1' if lab.strip() == '1' else lab.strip().upper())
        keep, kept_labels = [], []
        for i, edf_lab in enumerate(hdr['labels']):
            if not edf_lab.upper().startswith('EEG '): continue
            electrode = edf_lab[4:].strip().upper()
            if electrode not in official: continue
            if hdr['digmax'][i] == hdr['digmin'][i]: continue
            if any(k in edf_lab.upper() for k in ['ECG','EKG','EMG','EOG','VNS','ANNOT']): continue
            keep.append(i); kept_labels.append(edf_lab)
        fs = hdr['spr'][keep[0]] / hdr['recdur'] if keep else None
        if len(keep) < 8:
            return subj, ev, None, f'moins de 8 canaux EEG valides ({len(keep)})', kept_labels, fs
        if hdr['recdur'] != 1.0 or len(set(hdr['spr'].tolist())) != 1:
            return subj, ev, None, f"recdur/spr non uniforme {hdr['recdur']} {set(hdr['spr'].tolist())}", kept_labels, fs
        if fs < 256 or fs % 256 != 0:
            return subj, ev, None, f'fs {fs} non décimable entière vers 256', kept_labels, fs
        decim = int(fs // 256)
        onset, dur = int(ev['onset_s']), int(ev['duration_s'])
        seg_start_s = onset - 600
        seg_end_s = onset + int(math.ceil(dur / 10.0)) * 10  # fin dernière fenêtre event
        if seg_start_s < 0 or seg_end_s > hdr['nrecords']:
            return subj, ev, None, f'segment [{seg_start_s},{seg_end_s}) hors fichier nrec={hdr["nrecords"]}', kept_labels, fs
        rec_bytes = int(hdr['spr'].sum()) * 2
        b0 = hdr['header_bytes'] + seg_start_s * rec_bytes
        b1 = hdr['header_bytes'] + seg_end_s * rec_bytes - 1
        data = fetch_range(url, b0, b1, 'edf_segment', subj, ev['file'])
        partial_path = os.path.join(RAW, f"{subj}_{ev['file']}.partial")
        with open(partial_path, 'wb') as f: f.write(data)
        raw = np.frombuffer(data, dtype='<i2')
        nrec = seg_end_s - seg_start_s
        raw = raw[:nrec * int(hdr['spr'].sum())].reshape(nrec, -1)
        spr = hdr['spr']
        X = np.empty((nrec * int(spr[0]), len(keep)), dtype=np.float64)
        for j, c in enumerate(keep):
            blocks = raw[:, int(spr[:c].sum()):int(spr[:c].sum()) + int(spr[c])]
            dig = blocks.reshape(-1).astype(float)
            X[:, j] = ((dig - hdr['digmin'][c]) * (hdr['physmax'][c] - hdr['physmin'][c]) /
                       (hdr['digmax'][c] - hdr['digmin'][c]) + hdr['physmin'][c])
        if decim > 1: X = X[::decim]  # 512->256, échantillons pairs, sans filtre (gelé)
        assert len(X) == nrec * 256
        srows = []
        for rel in range(-600, dur, 10):
            a = int((rel + 600) * 256); w = X[a:a + 2560]
            if len(w) < 2560: continue
            phase = 'far_pre' if rel < -120 else ('peri_pre' if rel < 0 else 'event')
            rms = np.sqrt(np.mean(w*w, axis=0))
            ll = np.mean(np.abs(np.diff(w, axis=0)), axis=0)
            spec = np.abs(np.fft.rfft(w - w.mean(0), axis=0))**2
            freqs = np.fft.rfftfreq(len(w), 1/256)
            psd = spec.mean(1); m = (freqs >= 0.5) & (freqs <= 45)
            p = psd[m] / psd[m].sum()
            sent = -(p * np.log(p + 1e-15)).sum() / np.log(len(p))
            band = psd[(freqs >= 4) & (freqs <= 30)].sum() / psd[m].sum()
            mob = np.std(np.diff(w, axis=0), axis=0) / (np.std(w, axis=0) + 1e-9)
            zcr = np.mean(np.diff(np.sign(w), axis=0) != 0, axis=0)
            srows.append(dict(subject=subj, file=ev['file'], rang_liste=ev['rang_liste'],
                              onset_s=onset, duration_s=dur, rel_start_s=rel,
                              rel_end_s=rel + 10, phase=phase,
                              label_event=int(phase == 'event'),
                              log_rms=np.log(np.median(rms) + 1e-9),
                              log_line_length=np.log(np.median(ll) + 1e-9),
                              spectral_entropy=sent, band_ratio=band,
                              hjorth_mobility=np.median(mob),
                              zero_cross_rate=np.median(zcr),
                              n_channels=len(keep)))
        if not keep_raw:
            os.remove(partial_path)
        return subj, ev, srows, '', kept_labels, fs
    with ThreadPoolExecutor(max_workers=4) as ex:
        results = list(ex.map(process, heads))
    subj_info = {}
    for subj, ev, srows, excl, kept_labels, fs in results:
        subj_info[subj] = dict(file=ev['file'], rang_liste=int(ev['rang_liste']),
                               onset_s=int(ev['onset_s']), duration_s=int(ev['duration_s']),
                               channels=';'.join(kept_labels), n_channels=len(kept_labels),
                               fs_native=fs, exclusion=excl)
        if excl:
            exclusions.append(dict(subject=subj, raison=excl)); print(subj, 'EXCLU', excl)
        elif srows:
            rows.extend(srows)
    df = pd.DataFrame(rows)
    # Score figé, aucun réglage externe
    z = (df[FEATS].values - MU) / SD
    df['score_fige'] = 1 / (1 + np.exp(-(z @ W + B)))
    df['pred_seuil_fige'] = (df['score_fige'] >= THR).astype(int)
    prim = df[df.phase.isin(['far_pre', 'event'])].copy()
    finite = np.isfinite(prim[FEATS + ['score_fige']].values).all(axis=1)
    n_nonfinite = int((~finite).sum())
    prim_f = prim[finite]
    # Exclusion sujet >20% fenêtres primaires non finies (gelé)
    bad_subj = []
    for s, g in prim.groupby('subject'):
        frac = 1 - np.isfinite(g[FEATS].values).all(axis=1).mean()
        if frac > 0.20: bad_subj.append(s)
    if bad_subj:
        prim_f = prim_f[~prim_f.subject.isin(bad_subj)]
        for s in bad_subj: exclusions.append(dict(subject=s, raison='>20% fenêtres non finies'))
    y = prim_f.label_event.values
    out = dict(
        protocole_sha256='2fda5bf7b1522a340cca78e730d69a02a8c220e2bf1f0219fde9fc0b1b15ca09',
        n_sujets_selectionnes=len(selected), n_sujets_utilisables=int(prim_f.subject.nunique()),
        sujets_utilisables=sorted(prim_f.subject.unique().tolist()),
        exclusions=exclusions, n_fenetres_primaires=int(len(prim_f)),
        n_event=int(y.sum()), n_far_pre=int((1-y).sum()),
        n_fenetres_non_finies=n_nonfinite,
        auc_score_fige=auc(y, prim_f.score_fige),
        auc_baseline_rms=auc(y, prim_f.log_rms),
        auc_baseline_line_length=auc(y, prim_f.log_line_length),
        seuil_fige=THR,
        sensibilite_seuil_fige=float(((prim_f.pred_seuil_fige == 1) & (y == 1)).sum() / max(1, (y == 1).sum())),
        specificite_seuil_fige=float(((prim_f.pred_seuil_fige == 0) & (y == 0)).sum() / max(1, (y == 0).sum())),
        par_sujet={}, info_sujets=subj_info)
    for s, g in prim_f.groupby('subject'):
        out['par_sujet'][s] = dict(
            n=int(len(g)), event=int(g.label_event.sum()), far_pre=int((1-g.label_event).sum()),
            auc_score=auc(g.label_event, g.score_fige),
            auc_rms=auc(g.label_event, g.log_rms),
            auc_line_length=auc(g.label_event, g.log_line_length),
            sensibilite=float(((g.pred_seuil_fige == 1) & (g.label_event == 1)).sum() / max(1, (g.label_event == 1).sum())),
            specificite=float(((g.pred_seuil_fige == 0) & (g.label_event == 0)).sum() / max(1, (g.label_event == 0).sum())))
    abstention = out['n_sujets_utilisables'] < 3 or (len(prim) > 0 and n_nonfinite / len(prim) > 0.20)
    out['abstention'] = bool(abstention)
    out['porte_auc_ge_070'] = bool(out['auc_score_fige'] >= 0.70)
    out['porte_gain_rms_gt_003'] = bool(out['auc_score_fige'] > out['auc_baseline_rms'] + 0.03)
    out['tenu'] = bool(not abstention and out['porte_auc_ge_070'] and out['porte_gain_rms_gt_003'])
    df.to_csv(os.path.join(ROOT, 'fenetres_externes.csv'), index=False)
    evdf.to_csv(os.path.join(ROOT, 'evenements_externes.csv'), index=False)
    pd.DataFrame(downloads).sort_values(['subject', 'kind']).to_csv(
        os.path.join(ROOT, 'telechargements.csv'), index=False)
    json.dump(out, open(os.path.join(ROOT, 'resultats.json'), 'w'), indent=2, ensure_ascii=False)
    print(json.dumps(out, indent=2, ensure_ascii=False))

if __name__ == '__main__':
    main()
