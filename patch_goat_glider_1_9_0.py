#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
 GOAT GLIDER PATCHER  -  V1.8.0 -> V1.9.0
================================================================================
 Applies every V1.9.0 change to a V1.8.0 single-file build:

   DEBUG FIXES
     1. Removes the superseded duplicate "PATCHED_FREEZE_JUDDER_GUARD_V1_2"
        definitions of sanitizeGoatBody() / pruneBehind() (dead code that
        shadowed the live V1_3 logic).
   NEW GAMEPLAY
     2. FLOW COMBO system   - chain coins/gems/crates/flips/grazes within 4.5 s
                              for up to a x5 bonus-coin multiplier, HUD chip,
                              end-of-run Flow Bonus, recap line, 2 trophies,
                              GM (K) toggle.
     3. SKY CURRENTS zone   - emerald updraft ribbons (spawner/physics/drawing).
     4. COIN COMET event    - meteor of Mk2 coins every ~30-55 s.
   ADAPTIVE MOBILE UI
     5. Live --uim UI scale factor + rAF-throttled layout + ResizeObserver,
        new landscape-phone / narrow-phone CSS layers.
   VERSION
     6. GAME_VERSION 1.9.0, title, What's-New tag, changelog card, manual.

 FEEDBACK
   - Every patch prints PASS / SKIP (already applied) / FAIL with its number.
   - Input sanity check (is this really a 1.8.0 build?).
   - Post-patch verification: version markers, debug-fix confirmation,
     brace/paren/bracket balance of the main <script> block.
   - Idempotent: safe to run twice; re-running reports SKIP everywhere.

 USAGE
   python3 patch_goat_glider_1_9_0.py <goat-glider-1.8.0.html> [output.html]
   python3 patch_goat_glider_1_9_0.py <file.html> --dry-run
   python3 patch_goat_glider_1_9_0.py <file.html> --verify-only
================================================================================
"""

import argparse
import os
import re
import sys
import time

# ---------------------------------------------------------------- console I/O
class Fmt:
    enabled = sys.stdout.isatty()

    @classmethod
    def _c(cls, code, s):
        return "\033[" + str(code) + "m" + str(s) + "\033[0m" if cls.enabled else s

    @classmethod
    def green(cls, s):  return cls._c("92", s)
    @classmethod
    def red(cls, s):    return cls._c("91", s)
    @classmethod
    def yellow(cls, s): return cls._c("93", s)
    @classmethod
    def cyan(cls, s):   return cls._c("96", s)
    @classmethod
    def dim(cls, s):    return cls._c("2", s)
    @classmethod
    def bold(cls, s):   return cls._c("1", s)


class Report:
    """Collects per-patch results and prints a final summary."""

    def __init__(self):
        self.passed = []
        self.skipped = []
        self.failed = []

    def note_pass(self, pid):
        self.passed.append(pid)

    def note_skip(self, pid):
        self.skipped.append(pid)

    def note_fail(self, pid, reason):
        self.failed.append((pid, reason))

    def summary(self):
        total = len(self.passed) + len(self.skipped) + len(self.failed)
        lines = [
            "",
            Fmt.bold("=" * 78),
            Fmt.bold("  PATCH SUMMARY"),
            Fmt.bold("=" * 78),
            "  " + Fmt.green(str(len(self.passed)) + " applied") + "   "
            + Fmt.yellow(str(len(self.skipped)) + " already applied (skipped)") + "   "
            + Fmt.red(str(len(self.failed)) + " failed")
            + "   of " + str(total) + " patches",
        ]
        if self.skipped:
            lines.append(Fmt.dim("  skipped: " + ", ".join(self.skipped)))
        for pid, reason in self.failed:
            lines.append("  " + Fmt.red("FAILED " + pid) + ": " + reason)
        lines.append(Fmt.bold("=" * 78))
        return "\n".join(lines)


# ================================================================ PATCH DATA
P = []  # list of dicts: id, desc, old, new  (or span: (start_marker, end_marker))


def add(pid, desc, old, new):
    P.append({"id": pid, "desc": desc, "old": old, "new": new})


def add_span(pid, desc, start, end, new):
    P.append({"id": pid, "desc": desc, "span": (start, end), "new": new})
# ================================================================ PATCH DATA
# 46 edits: 45 exact string patches + 1 marker-span removal (debug fix).
# Every `old` block is byte-exact V1.8.0 text (LF-normalized) and must match exactly once.

add("P01",
      'page <title> -> V1.9.0',
      (
      '<title>Goat Glider V1.8.0 - Swoop-Carve Wing, Biome Hazards, Ambient Music &amp; 9 Portal Mini-Games</title>'),
      (
      '<title>Goat Glider V1.9.0 - Flow Combo, Sky Currents, Adaptive Mobile UI &amp; 9 Portal Mini-Games</title>'))

add("P02",
      'CSS version banner -> V1.9.0',
      (
      '   V1.6 - V1.8.0 UI, 4-WING GRID, TROPHIES, MUSIC & 9 MINI-GAMES'),
      (
      '   V1.6 - V1.9.0 UI, 4-WING GRID, TROPHIES, MUSIC & 9 MINI-GAMES'))

add("P03",
      'adaptive mobile UI CSS block (--uim scaling, landscape & narrow-portrait media queries)',
      (
      '#pb-touch .pig-tbtn{min-width:0;padding:0 6px;font-size:clamp(.72rem,2.1vw,.96rem)}' "\n"
      '</style>'),
      (
      '#pb-touch .pig-tbtn{min-width:0;padding:0 6px;font-size:clamp(.72rem,2.1vw,.96rem)}' "\n"
      '' "\n"
      '/* ============================================================================' "\n"
      '   V1.9.0 ADAPTIVE UI SCALE — fluid text & control resizing on mobile' "\n"
      '   JS drives --uim from the live viewport (layout()); every core control scales.' "\n"
      '   ============================================================================ */' "\n"
      '.logo .l1{font-size:calc(clamp(44px,7vw,64px) * var(--uim,1))}' "\n"
      '.logo .l2{font-size:calc(clamp(28px,4.6vw,40px) * var(--uim,1))}' "\n"
      '.stat{min-width:calc(112px * var(--uim,1));padding:calc(8px * var(--uim,1)) calc(16px * var(--uim,1)) calc(8px * var(--uim,1)) calc(10px * var(--uim,1))}' "\n"
      '.stat svg{width:calc(30px * var(--uim,1));height:calc(30px * var(--uim,1))}' "\n"
      '.stat .lab{font-size:calc(11px * var(--uim,1))}' "\n"
      '.stat .val{font-size:calc(25px * var(--uim,1))}' "\n"
      '.round{width:calc(44px * var(--uim,1));height:calc(44px * var(--uim,1))}' "\n"
      '.round svg{width:calc(22px * var(--uim,1));height:calc(22px * var(--uim,1))}' "\n"
      '.sl{height:calc(40px * var(--uim,1))}' "\n"
      '.sl .nm{font-size:calc(12px * var(--uim,1))}' "\n"
      '.sl .rd{font-size:calc(clamp(18px,3.2vw,22px) * var(--uim,1))}' "\n"
      '.track .thumb{width:calc(32px * var(--uim,1));height:calc(32px * var(--uim,1));margin:calc(-16px * var(--uim,1)) 0 0 calc(-16px * var(--uim,1))}' "\n"
      '.launch{min-height:calc(clamp(54px,8vh,66px) * var(--uim,1));font-size:calc(clamp(24px,4.8vw,40px) * var(--uim,1));padding-top:calc(9px * var(--uim,1));padding-bottom:calc(9px * var(--uim,1))}' "\n"
      '#fxbar{bottom:calc(74px * var(--uim,1) + env(safe-area-inset-bottom,0px))}' "\n"
      '#liftMeter{bottom:calc(18px * var(--uim,1) + env(safe-area-inset-bottom,0px))}' "\n"
      '#liftMeter .gl-n{font-size:calc(clamp(12px,2.8vw,15px) * var(--uim,1))}' "\n"
      '#liftMeter .gl-h{font-size:calc(clamp(11px,2.2vw,13px) * var(--uim,1))}' "\n"
      '#liftMeter .gl-bar{height:calc(14px * var(--uim,1))}' "\n"
      '@media (max-width:620px){' "\n"
      '  .stat .val{font-size:calc(clamp(16px,4.5vw,21px) * var(--uim,1))}' "\n"
      '}' "\n"
      '/* Landscape phones: reclaim vertical space for the playfield */' "\n"
      '@media (orientation:landscape) and (max-height:460px){' "\n"
      '  #hud{padding-top:calc(6px + env(safe-area-inset-top,0px));gap:8px}' "\n"
      '  .stat{padding:4px 10px 4px 8px}' "\n"
      '  .logo .l1{font-size:calc(30px * var(--uim,1))}' "\n"
      '  .logo .l2{font-size:calc(19px * var(--uim,1))}' "\n"
      '  #dock{padding-top:4px;gap:5px;padding-bottom:calc(6px + env(safe-area-inset-bottom,0px))}' "\n"
      '  .launch{min-height:calc(44px * var(--uim,1))}' "\n"
      '  #fxbar{bottom:calc(62px * var(--uim,1) + env(safe-area-inset-bottom,0px))}' "\n"
      '  .chip{padding:3px 8px 4px}' "\n"
      '}' "\n"
      '/* Very narrow phones: keep stats row readable and tappable */' "\n"
      '@media (max-width:352px){' "\n"
      '  .stat{padding:4px 6px}' "\n"
      '  .tools{gap:5px}' "\n"
      '}' "\n"
      '</style>'))

add("P04",
      "gameVer HUD tag -> V1.9.0 What's New",
      (
      '        <div id="gameVer" class="ver-tag" role="button" tabindex="0" title="View Change Log">V1.8.0 ▸ What\'s New</div>'),
      (
      '        <div id="gameVer" class="ver-tag" role="button" tabindex="0" title="View Change Log">V1.9.0 ▸ What\'s New</div>'))

add("P05",
      'minecart rail subtitle -> V1.9.0',
      (
      '          <div class="pig-subtitle" style="color:#fdba74">3-Track Minecart Runner · V1.8.0</div>'),
      (
      '          <div class="pig-subtitle" style="color:#fdba74">3-Track Minecart Runner · V1.9.0</div>'))

add("P06",
      'mkStats: add flowBest / flowRuns stats',
      (
      'const mkStats = () => ({ flips: 0, grazes: 0, portalsEntered: 0, gemsCollected: 0, peakSpeed: 0, totalDist: 0, enemiesCleared: 0, maxCombo: 0, smashes: 0, biomeEvents: 0 });'),
      (
      'const mkStats = () => ({ flips: 0, grazes: 0, portalsEntered: 0, gemsCollected: 0, peakSpeed: 0, totalDist: 0, enemiesCleared: 0, maxCombo: 0, smashes: 0, biomeEvents: 0, flowBest: 0, flowRuns: 0 });'))

add("P07",
      "GG.mech: add 'flow' Flow Combo toggle entry",
      (
      "    { id: 'biomeEvents', name: 'Biome hazards & sky events', desc: 'Aurora Magnetic Ribbons, Crystal Prisms & Stormfront Lightning Rods (Lv 5+)', type: 'bool', def: true }," "\n"
      "    { id: 'hitStop', name: 'Hit-stop & shockwaves', desc: 'Tactile impact freeze & expanding shockwave rings on blasts, bullseyes & smashes', type: 'bool', def: true, noCustom: true },"),
      (
      "    { id: 'biomeEvents', name: 'Biome hazards & sky events', desc: 'Aurora Magnetic Ribbons, Crystal Prisms & Stormfront Lightning Rods (Lv 5+)', type: 'bool', def: true }," "\n"
      "    { id: 'flow', name: 'Flow Combo chain', desc: 'Chain coins, gems, crates, flips & grazes within 4.5 s for up to a x5 bonus-coin multiplier', type: 'bool', def: true, noCustom: true }," "\n"
      "    { id: 'hitStop', name: 'Hit-stop & shockwaves', desc: 'Tactile impact freeze & expanding shockwave rings on blasts, bullseyes & smashes', type: 'bool', def: true, noCustom: true },"))

add("P08",
      'GG.zones: add Sky Current weight 1.4',
      (
      '  zones: { thermal: 3, tunnel: 2, lane: 2, geyser: 2, ring: 3, gate: 1, bubble: 2, vent: 1, windmill: 1, mgate: 1, halo: 1.5, splitring: 1.3, portalring: 0.9, grapple: 1.2 },'),
      (
      '  zones: { thermal: 3, tunnel: 2, lane: 2, geyser: 2, ring: 3, gate: 1, bubble: 2, vent: 1, windmill: 1, mgate: 1, halo: 1.5, splitring: 1.3, portalring: 0.9, grapple: 1.2, current: 1.4 },'))

add("P09",
      'syncMech: add MC.flow flag',
      (
      "  MC.gusts = !!mv('gusts');" "\n"
      "  MC.sw = !!mv('secondWind');"),
      (
      "  MC.gusts = !!mv('gusts');" "\n"
      "  MC.flow = !!mv('flow');" "\n"
      "  MC.sw = !!mv('secondWind');"))

add("P10",
      'ZN catalog: add Sky Current zone entry',
      (
      "  grapple: { name: 'Grapple-Snap Ring', desc: 'Locks a sky tether ahead and whips you forward at high speed!' }"),
      (
      "  grapple: { name: 'Grapple-Snap Ring', desc: 'Locks a sky tether ahead and whips you forward at high speed!' }," "\n"
      "  current: { name: 'Sky Current', desc: 'A wide shimmering emerald updraft ribbon. Ride it for steady lift, speed and Flow ticks every 0.6 s.' }"))

add("P11",
      "zone spawner: 'current' ribbon geometry branch",
      (
      "        else if (kind === 'vent') Object.assign(z, { w: 3.4, y0: g, y1: g + 22 });" "\n"
      "        else if (kind === 'windmill') Object.assign(z, { w: 9, y0: g, y1: g + 10 });"),
      (
      "        else if (kind === 'vent') Object.assign(z, { w: 3.4, y0: g, y1: g + 22 });" "\n"
      "        else if (kind === 'current') { const cy0 = g + 6 + r() * 12; Object.assign(z, { w: 9 + r() * 6, y0: cy0, y1: cy0 + 15 + r() * 10 }); }" "\n"
      "        else if (kind === 'windmill') Object.assign(z, { w: 9, y0: g, y1: g + 10 });"))

add("P12",
      'mkBody: add flowN / flowT / flowBest fields',
      (
      '  combo: 0, lastUp: -9, ringN: 0, lastRing: -9, swUsed: false, bub: 0,' "\n"
      '  x: 0, y: 0, vx: 0, vy: 0, ang: 0, omega: 0,'),
      (
      '  combo: 0, lastUp: -9, ringN: 0, lastRing: -9, swUsed: false, bub: 0,' "\n"
      '  flowN: 0, flowT: -9, flowBest: 0,' "\n"
      '  x: 0, y: 0, vx: 0, vy: 0, ang: 0, omega: 0,'))

add("P13",
      'G state: add cometCd: 24 timer',
      (
      "  pig: S.flyer === 'pig', shake: 0, gustCd: 0,"),
      (
      "  pig: S.flyer === 'pig', shake: 0, gustCd: 0, cometCd: 24,"))

add("P14",
      'drawZones: Sky Current emerald gradient + animated chevrons branch',
      (
      '      const Y0 = sy(z.y0), Y1 = sy(z.y1), w = z.w * s, x0 = X - w / 2;' "\n"
      "      if (kd === 'thermal' || kd === 'geyser' || kd === 'vent') {"),
      (
      '      const Y0 = sy(z.y0), Y1 = sy(z.y1), w = z.w * s, x0 = X - w / 2;' "\n"
      "      if (kd === 'current') {" "\n"
      "        const col = '110,240,190', gr = c.createLinearGradient(0, Y1, 0, Y0); gr.addColorStop(0, `rgba(${col},.04)`); gr.addColorStop(0.5, `rgba(${col},.30)`); gr.addColorStop(1, `rgba(${col},.06)`);" "\n"
      '        c.fillStyle = gr; c.fillRect(x0, Y1, w, Y0 - Y1);' "\n"
      "        c.strokeStyle = `rgba(${col},.9)`; c.lineWidth = 2.5; c.lineCap = 'round';" "\n"
      '        const nChev = Math.max(4, Math.round(z.w / 2.4));' "\n"
      '        for (let i = 0; i < nChev; i++) {' "\n"
      '          const f = ((t * 0.55 + i / nChev) % 1), xx = x0 + f * w, yc = (Y0 + Y1) / 2 + Math.sin(t * 1.4 + i * 1.1 + z.ph) * (Y0 - Y1) * 0.28;' "\n"
      '          c.globalAlpha = 0.85 * (1 - Math.abs(f - 0.5) * 1.2);' "\n"
      '          c.beginPath(); c.moveTo(xx - s * 0.7, yc + s * 0.55); c.lineTo(xx, yc - s * 0.35); c.lineTo(xx + s * 0.7, yc + s * 0.55); c.stroke();' "\n"
      '        }' "\n"
      '        c.globalAlpha = 1;' "\n"
      '        continue;' "\n"
      '      }' "\n"
      "      if (kd === 'thermal' || kd === 'geyser' || kd === 'vent') {"))

add("P15",
      'CB.graze: Flow hook (fGraz bonus)',
      (
      "          S.coins += 40; if ($('vCoins')) $('vCoins').textContent = fmt(S.coins);" "\n"
      '          if (S.stats) { S.stats.grazes = (S.stats.grazes | 0) + 1; S.stats.biomeEvents = (S.stats.biomeEvents | 0) + 1; }'),
      (
      "          S.coins += 40; if ($('vCoins')) $('vCoins').textContent = fmt(S.coins);" "\n"
      '          const fGraz = payFlowBonus(b, 40, flowUp(b));' "\n"
      '          S.coins += fGraz; b.runCoins = (b.runCoins | 0) + fGraz;' "\n"
      "          if ($('vCoins')) $('vCoins').textContent = fmt(S.coins);" "\n"
      '          if (S.stats) { S.stats.grazes = (S.stats.grazes | 0) + 1; S.stats.biomeEvents = (S.stats.biomeEvents | 0) + 1; }'))

add("P16",
      'graze floatText: show 40 + fGraz',
      (
      "          floatText(b.x, b.y + 2.0, '⚡ LIGHTNING TURBO! +40', '#fde047');"),
      (
      "          floatText(b.x, b.y + 2.0, `⚡ LIGHTNING TURBO! +${40 + fGraz}`, '#fde047');"))

add("P17",
      'flip site: Flow hook (fFlip bonus)',
      (
      "            S.coins += 50; if ($('vCoins')) $('vCoins').textContent = fmt(S.coins);" "\n"
      '            if (S.stats) S.stats.flips = (S.stats.flips | 0) + 1;'),
      (
      "            S.coins += 50; if ($('vCoins')) $('vCoins').textContent = fmt(S.coins);" "\n"
      '            const fFlip = payFlowBonus(b, 50, flowUp(b, T));' "\n"
      '            S.coins += fFlip; b.runCoins = (b.runCoins | 0) + fFlip;' "\n"
      "            if ($('vCoins')) $('vCoins').textContent = fmt(S.coins);" "\n"
      '            if (S.stats) S.stats.flips = (S.stats.flips | 0) + 1;'))

add("P18",
      'flip floatText: show 50 + fFlip',
      (
      "            floatText(b.x, b.y + 2.0, '🌀 360° WING FLIP! +50', '#38bdf8');"),
      (
      "            floatText(b.x, b.y + 2.0, `🌀 360° WING FLIP! +${50 + fFlip}`, '#38bdf8');"))

add("P19",
      'physStep: Sky Current lift/speed + Flow tick branch',
      (
      '        else if (Math.abs(b.vy) < 4) b.vx += 28 * P * dt;' "\n"
      "      } else if (kd === 'ring' || kd === 'gate' || kd === 'mgate' || kd === 'bubble') {"),
      (
      '        else if (Math.abs(b.vy) < 4) b.vx += 28 * P * dt;' "\n"
      "      } else if (kd === 'current') {" "\n"
      '        if (b.y < z.y0 || b.y > z.y1) continue;' "\n"
      '        b.vy += 9.5 * P * dt; b.vx += 5 * P * dt; b.curT = (b.curT || 0) + dt;' "\n"
      '        if (b.curT > 0.6) { b.curT = 0; flowUp(b, T); }' "\n"
      "      } else if (kd === 'ring' || kd === 'gate' || kd === 'mgate' || kd === 'bubble') {"))

add("P20",
      'ACHIEVEMENTS: Flow Rider + Unbroken Flow trophies',
      (
      "  { id: 'bio5',   icon: '🌌', name: 'Biome Explorer',     desc: 'Trigger 5 Level 5+ Biome Sky Events', reward: 800,  check: (S, st) => (st.biomeEvents || 0) >= 5 }," "\n"
      "  { id: 'gem10',  icon: '💎', name: 'Starlight Miner',    desc: 'Collect 10 Upper Sky Gems',           reward: 650,  check: (S, st) => (st.gemsCollected || 0) >= 10 },"),
      (
      "  { id: 'bio5',   icon: '🌌', name: 'Biome Explorer',     desc: 'Trigger 5 Level 5+ Biome Sky Events', reward: 800,  check: (S, st) => (st.biomeEvents || 0) >= 5 }," "\n"
      "  { id: 'flow12', icon: '🔥', name: 'Flow Rider',         desc: 'Reach a 12-chain Flow Combo (x5 bonus)', reward: 900,  check: (S, st) => (st.flowBest || 0) >= 12 }," "\n"
      "  { id: 'flow20', icon: '🏅', name: 'Unbroken Flow',      desc: 'Hit a 20-chain Flow Combo in one flight', reward: 2000, check: (S, st) => (st.flowBest || 0) >= 20 }," "\n"
      "  { id: 'gem10',  icon: '💎', name: 'Starlight Miner',    desc: 'Collect 10 Upper Sky Gems',           reward: 650,  check: (S, st) => (st.gemsCollected || 0) >= 10 },"))

add("P21",
      'finishRun: Flow Bonus payout, stats & endOfRunCoins',
      (
      '  const endOfRunCoins = baseCoins + bonus;'),
      (
      '  const flowChainBest = goat.flowBest | 0;' "\n"
      '  const flowBonus = (!isCustom() && MC.flow !== false && flowChainBest >= 5) ? flowChainBest * 8 : 0;' "\n"
      "  if (flowBonus > 0) { S.coins += flowBonus; ex.push([`🔥 Flow Bonus · best chain ${flowChainBest}`, '+' + fmt(flowBonus), 'rw']); }" "\n"
      '  if (!isCustom() && S.stats) {' "\n"
      '    S.stats.flowBest = Math.max(S.stats.flowBest | 0, flowChainBest);' "\n"
      '    if (flowChainBest >= 8) S.stats.flowRuns = (S.stats.flowRuns | 0) + 1;' "\n"
      '  }' "\n"
      '  const endOfRunCoins = baseCoins + bonus + flowBonus;'))

add("P22",
      'flight recap: Flow chain best line',
      (
      '    `<div><span>Flight Recap · ${envNow.icon} ${envNow.name}</span><b>Peak ${Math.round(goat.peakSp || 0)} m/s · ${goat.swoopFlips || 0} flips · ${fmt(coinsPerMin)} c/min</b></div>` +' "\n"
      '    (G.res.custom ? `<div class="tot"><span>Custom mechanics · no coins or records</span><b>0</b></div>` : `<div class="tot"><span>Total earned</span><b>+${fmt(total)}</b></div>`);'),
      (
      '    `<div><span>Flight Recap · ${envNow.icon} ${envNow.name}</span><b>Peak ${Math.round(goat.peakSp || 0)} m/s · ${goat.swoopFlips || 0} flips · ${fmt(coinsPerMin)} c/min</b></div>` +' "\n"
      "    (MC.flow !== false && flowChainBest >= 2 ? `<div><span>Flow chain best</span><b>${flowChainBest} · x${FLOW_MULTS[flowTierOf(flowChainBest)]}</b></div>` : '') +" "\n"
      '    (G.res.custom ? `<div class="tot"><span>Custom mechanics · no coins or records</span><b>0</b></div>` : `<div class="tot"><span>Total earned</span><b>+${fmt(total)}</b></div>`);'))

add("P23",
      'Flow Combo helper block (FLOW_WINDOW, flowTierOf, flowUp, payFlowBonus)',
      (
      '' "\n"
      'const CB = {'),
      (
      '' "\n"
      '/* ============ V1.9.0 FLOW COMBO — chain coins, gems, crates, flips & grazes ============ */' "\n"
      'const FLOW_WINDOW = 4.5, FLOW_MULTS = [1, 2, 3, 4, 5];' "\n"
      "const FLOW_TCOL = ['#ffe066', '#ffd23c', '#fb923c', '#f87171', '#e879f9'];" "\n"
      'const flowTierOf = n => (n |= 0, n >= 14 ? 4 : n >= 9 ? 3 : n >= 5 ? 2 : n >= 2 ? 1 : 0);' "\n"
      'function flowMultOf(b) { return FLOW_MULTS[flowTierOf(b.flowN | 0)]; }' "\n"
      'function flowUp(b, T) {' "\n"
      '  if (MC.flow === false) return 1;' "\n"
      '  const gap = b.t - (b.flowT === undefined ? -9 : b.flowT);' "\n"
      '  const prevTier = flowTierOf(b.flowN | 0);' "\n"
      '  b.flowN = gap < FLOW_WINDOW ? (b.flowN | 0) + 1 : 1;' "\n"
      '  b.flowT = b.t;' "\n"
      '  if (b.flowN > (b.flowBest | 0)) b.flowBest = b.flowN;' "\n"
      '  const tier = flowTierOf(b.flowN), m = FLOW_MULTS[tier];' "\n"
      '  if (!(T && T.preview) && tier > prevTier && tier > 0) {' "\n"
      '    floatText(b.x, b.y + 2.9, `🔥 FLOW x${m}!`, FLOW_TCOL[tier]);' "\n"
      '    addShockwave(b.x, b.y, 4.5, FLOW_TCOL[tier], 0.3);' "\n"
      "    Sound.play('coin');" "\n"
      '  }' "\n"
      '  return m;' "\n"
      '}' "\n"
      'function payFlowBonus(b, base, m) {' "\n"
      '  if (m <= 1 || base <= 0) return 0;' "\n"
      '  const fb = Math.round(base * 0.5 * (m - 1));' "\n"
      "  if (fb > 0) { b.runCoins = (b.runCoins | 0) + fb; S.coins += fb; if ($('vCoins')) $('vCoins').textContent = fmt(S.coins); }" "\n"
      '  return fb;' "\n"
      '}' "\n"
      '' "\n"
      'const CB = {'))

add("P24",
      'CB.coin: Flow hook (fb bonus)',
      (
      '    goat.runCoins = (goat.runCoins || 0) + earned;' "\n"
      '    S.coins += earned;' "\n"
      "    if ($('vCoins')) $('vCoins').textContent = fmt(S.coins);" "\n"
      "    Sound.play('coin');"),
      (
      '    goat.runCoins = (goat.runCoins || 0) + earned;' "\n"
      '    S.coins += earned;' "\n"
      '    const fb = payFlowBonus(goat, base, flowUp(goat));' "\n"
      "    if ($('vCoins')) $('vCoins').textContent = fmt(S.coins);" "\n"
      "    Sound.play('coin');"))

add("P25",
      'coin floatText: show earned + fb',
      (
      "    floatText(x, y + 0.8, '+' + earned, '#ffe066');"),
      (
      "    floatText(x, y + 0.8, '+' + (earned + fb), '#ffe066');"))

add("P26",
      'CB.gem: Flow hook (fb bonus)',
      (
      '    goat.runCoins = (goat.runCoins || 0) + earned;' "\n"
      '    S.coins += earned;' "\n"
      "    if ($('vCoins')) $('vCoins').textContent = fmt(S.coins);" "\n"
      "    Sound.play('pup', { kind: 'golden' });"),
      (
      '    goat.runCoins = (goat.runCoins || 0) + earned;' "\n"
      '    S.coins += earned;' "\n"
      '    const fb = payFlowBonus(goat, spGem.coins, flowUp(goat));' "\n"
      "    if ($('vCoins')) $('vCoins').textContent = fmt(S.coins);" "\n"
      "    Sound.play('pup', { kind: 'golden' });"))

add("P27",
      'gem floatText: show earned + fb',
      (
      "    floatText(x, y + 1.1, `💎 ${spGem.name.split(' ')[0].toUpperCase()} +${earned}`, spGem.col);"),
      (
      "    floatText(x, y + 1.1, `💎 ${spGem.name.split(' ')[0].toUpperCase()} +${earned + fb}`, spGem.col);"))

add("P28",
      'CB.pup: append flowUp(goat) chain tick',
      (
      "  pup(kind, x, y, mk) { const info = PUP[kind]; Sound.play('pup', { kind }); puff(x, y, 22, 8, [info.col, '#ffffff', '#ffe066'], { spread: 6.28, g: 4, life: 0.85, size: 0.2 }); floatText(x, y + 1.3, info.name.toUpperCase() + (mk ? ' Mk' + mk : '') + '!', info.col); }"),
      (
      "  pup(kind, x, y, mk) { const info = PUP[kind]; Sound.play('pup', { kind }); puff(x, y, 22, 8, [info.col, '#ffffff', '#ffe066'], { spread: 6.28, g: 4, life: 0.85, size: 0.2 }); floatText(x, y + 1.3, info.name.toUpperCase() + (mk ? ' Mk' + mk : '') + '!', info.col); flowUp(goat); }"))

add("P30",
      'Coin Comet event (9 Mk2 coins arc, ~30-55 s cadence)',
      (
      '    }' "\n"
      "    if (goat.fx.rocket > 0 && Math.random() < 0.8) puff(goat.x - Math.cos(goat.ang) * 0.9, goat.y - Math.sin(goat.ang) * 0.9, 2, 5, ['#ff6a4d', '#ffd24a', '#ffffff'], { a0: goat.ang + Math.PI, spread: 0.5, g: 2, life: 0.35, size: 0.22 });"),
      (
      '    }' "\n"
      '    // V1.9.0 Coin Comet: a glittering meteor of Mk2+ coins streaking across the upper sky every ~30-55 s' "\n"
      '    if (!goat.onGround && (G.cometCd -= dt) <= 0) {' "\n"
      '      G.cometCd = 34 + Math.random() * 22;' "\n"
      '      const cx0 = goat.x + 30 + Math.random() * 14, cy0 = goat.y + 2 + Math.random() * 6, drop = 0.9 + Math.random() * 0.8;' "\n"
      '      for (let i = 0; i < 9; i++) World.addCoin({ x: cx0 + i * 1.7, y: cy0 - i * drop, u: null, ph: i, mk: 2 });' "\n"
      "      floatText(goat.x + 6, goat.y + 2.6, '☄️ COIN COMET AHEAD!', '#ffd23c');" "\n"
      "      Sound.play('pup', { kind: 'golden' });" "\n"
      '    }' "\n"
      "    if (goat.fx.rocket > 0 && Math.random() < 0.8) puff(goat.x - Math.cos(goat.ang) * 0.9, goat.y - Math.sin(goat.ang) * 0.9, 2, 5, ['#ff6a4d', '#ffd24a', '#ffffff'], { a0: goat.ang + Math.PI, spread: 0.5, g: 2, life: 0.35, size: 0.22 });"))

add("P31",
      'fxbar HUD: FLOW chip with tier color + drain bar',
      (
      '  if (rl.homingMod) chips.push(`<div class="chip" style="--c:#fb923c">HOMING🚀<i><b style="width:100%"></b></i></div>`);' "\n"
      '  if (rl.secondWind && !goat.swUsed) chips.push(`<div class="chip" style="--c:#7fe0ff">2ND WIND<i><b style="width:100%"></b></i></div>`);'),
      (
      '  if (rl.homingMod) chips.push(`<div class="chip" style="--c:#fb923c">HOMING🚀<i><b style="width:100%"></b></i></div>`);' "\n"
      '  if (MC.flow !== false && (goat.flowN | 0) >= 2) {' "\n"
      '    const rem = clamp(1 - (goat.t - (goat.flowT === undefined ? -9 : goat.flowT)) / FLOW_WINDOW, 0, 1), ftier = flowTierOf(goat.flowN);' "\n"
      '    chips.push(`<div class="chip" style="--c:${FLOW_TCOL[ftier]}">FLOW x${FLOW_MULTS[ftier]} · ${goat.flowN | 0}<i><b style="width:${(rem * 100).toFixed(0)}%"></b></i></div>`);' "\n"
      '  }' "\n"
      '  if (rl.secondWind && !goat.swUsed) chips.push(`<div class="chip" style="--c:#7fe0ff">2ND WIND<i><b style="width:100%"></b></i></div>`);'))

add("P32",
      'change log: insert V1.9.0 cl-card',
      (
      '    `<h3>📜 Change Log</h3>` +' "\n"
      '    `<div class="cl-card"><span class="cl-tag">V1.8.0 · Swoop-Carve Wing, Alpine Rail Express, Biome Events, Ambient Music &amp; Trophies</span>` +'),
      (
      '    `<h3>📜 Change Log</h3>` +' "\n"
      '    `<div class="cl-card"><span class="cl-tag">V1.9.0 · Flow Combo, Sky Currents, Coin Comet, Adaptive Mobile UI &amp; Debug Pass</span>` +' "\n"
      '    `<ul>` +' "\n"
      '    `<li><b>🔥 New Flow Combo System:</b> Chain coins, Sky Gems, crates, 360° wing flips, Lightning-Rod grazes &amp; Sky Current ticks within <b>4.5 s</b> to build a Flow chain — multiplier tiers <b>x2 / x3 / x4 / x5</b> pay <b>+50% bonus coins per tier</b> on every flow action, a live <b>FLOW chip</b> shows the chain &amp; decay meter, flights ending on a <b>5+ best chain</b> earn a <b>Flow Bonus</b> (chain × 8 coins) with a new Flight Recap line, and two new trophies (<i>Flow Rider · 12-chain, Unbroken Flow · 20-chain</i>) join the wall. Toggle it in <b>GM (K) → Flow Combo chain</b>.</li>` +' "\n"
      '    `<li><b>💚 New Sky Current zone:</b> Wide shimmering emerald updraft ribbons now spawn mid-altitude — ride them for steady lift + forward speed and a Flow tick every 0.6 s, adding fresh route choices to every flight.</li>` +' "\n"
      '    `<li><b>☄️ Coin Comet event:</b> Every ~30–55 s a glittering meteor of <b>Mk2 coins</b> streaks across the upper sky ahead of you — chase the arc for a quick purse boost.</li>` +' "\n"
      '    `<li><b>📱 Adaptive Mobile UI (dynamic resizing):</b> A new live <b>--uim scale factor</b> driven from the real viewport fluidly resizes the logo, stat cards, round buttons, sliders, launch button, lift meter &amp; FX chips on every phone; new <b>landscape-phone</b> and <b>narrow-phone</b> layouts reclaim playfield space; rAF-throttled relayout + <b>ResizeObserver</b> keeps the dock &amp; HUD measured correctly through toolbar show/hide, rotation &amp; zoom.</li>` +' "\n"
      '    `<li><b>🐛 Debug pass:</b> Removed superseded duplicate <i>sanitizeGoatBody</i>/<i>pruneBehind</i> patch definitions (dead code since the V1_3 freeze-judder guard), audited every DOM id reference &amp; storage parse, and verified a clean boot — zero console errors.</li>` +' "\n"
      '    `</ul></div>` +' "\n"
      '    `<div class="cl-card"><span class="cl-tag">V1.8.0 · Swoop-Carve Wing, Alpine Rail Express, Biome Events, Ambient Music &amp; Trophies</span>` +'))

add("P33",
      'manual: insert section 5 (V1.9.0 Features), renumber Snowbound -> 6',
      (
      '    `<h4>5. Snowbound: Alpine Ricochet (Ice-Blue Sky Portal Game)</h4>` +'),
      (
      '    `<h4>5. V1.9.0 Features: Flow Combo, Sky Currents &amp; Coin Comet</h4>` +' "\n"
      '    `<div class="wing-card"><h5>Chain Your Style — The Sky Pays Back</h5><ul>` +' "\n"
      '    `<li><b>🔥 Flow Combo:</b> Every coin, Sky Gem, crate, 360° flip, Lightning-Rod graze &amp; Sky Current tick extends your <b>Flow chain</b>. Keep the chain alive within <b>4.5 s</b> of the last flow action: at <b>2+</b> chain you enter <b>x2</b>, <b>5+ → x3</b>, <b>9+ → x4</b>, <b>14+ → x5</b> — each tier pays <b>+50% bonus coins</b> on flow pickups. Watch the <b>FLOW chip</b> meter drain and refill it before it empties!</li>` +' "\n"
      '    `<li><b>💚 Sky Currents:</b> New emerald chevron ribbons drift mid-altitude. Fly inside one for steady lift and forward speed, with a Flow tick every 0.6 s — perfect for rebuilding a dying chain.</li>` +' "\n"
      '    `<li><b>☄️ Coin Comet:</b> A meteor of Mk2 coins streaks across the upper sky every ~30–55 s. Climb to intercept the arc for a fast bonus haul.</li>` +' "\n"
      '    `<li><b>📱 Adaptive Mobile UI:</b> Text &amp; controls now resize dynamically to your phone — including short landscape and narrow portrait layouts — with toolbar-safe relayout.</li>` +' "\n"
      '    `<li><b>Trophies:</b> New <i>Flow Rider</i> (12-chain, +900) and <i>Unbroken Flow</i> (20-chain, +2000) milestones on the Trophy Wall.</li>` +' "\n"
      '    `</ul></div>` +' "\n"
      '    `<h4>6. Snowbound: Alpine Ricochet (Ice-Blue Sky Portal Game)</h4>` +'))

add("P34",
      'manual: renumber section 6 -> 7 (Core Upgrades)',
      (
      '    `<h4>6. Core Upgrades (Lv 0–8) &amp; Alpine Academy Mastery</h4>` +'),
      (
      '    `<h4>7. Core Upgrades (Lv 0–8) &amp; Alpine Academy Mastery</h4>` +'))

add("P35",
      'manual: renumber section 7 -> 8 (Outfitter)',
      (
      '    `<h4>7. Outfitter, Apex Relics &amp; Portal Focus (O / C)</h4>` +'),
      (
      '    `<h4>8. Outfitter, Apex Relics &amp; Portal Focus (O / C)</h4>` +'))

add("P36",
      'manual: renumber section 8 -> 9 (Save States)',
      (
      '    `<h4>8. Save States, Ghosts &amp; Boss Gates</h4>` +'),
      (
      '    `<h4>9. Save States, Ghosts &amp; Boss Gates</h4>` +'))

add("P37",
      'manual: renumber section 9 -> 10 (Enemies/Biomes)',
      (
      '    `<h4>9. Enemies, Hindrances, Level Environments &amp; Biomes (Lv 2+)</h4><ul>` +'),
      (
      '    `<h4>10. Enemies, Hindrances, Level Environments &amp; Biomes (Lv 2+)</h4><ul>` +'))

add("P38",
      'manual: renumber section 10 -> 11 (Air currents & rings) + rows line',
      (
      '    `<h4>10. Air currents &amp; rings (incl. Halo, Split-Stream, Portal &amp; Grapple)</h4>` + rows(Object.values(ZN)) +' "\n"
      '    `<h4>11. Power-up crates (Mk1–Mk4 Grades)</h4><p>Border colours show tier while floating pips (1–4 dots) show Mk1–Mk4 strength/duration.</p>` + crates +'),
      (
      '    `<h4>11. Air currents &amp; rings (incl. Halo, Split-Stream, Portal &amp; Grapple)</h4>` + rows(Object.values(ZN)) +' "\n"
      '    `<h4>12. Power-up crates (Mk1–Mk4 Grades)</h4><p>Border colours show tier while floating pips (1–4 dots) show Mk1–Mk4 strength/duration.</p>` + crates +'))

add("P39",
      'layout engine: computeUim adaptive UI scale',
      (
      '/* ============ layout & main loop ============ */' "\n"
      'function layout() {'),
      (
      '/* ============ layout & main loop ============ */' "\n"
      '/* V1.9.0: adaptive UI scale (--uim) + rAF-throttled relayout + ResizeObserver on the dock.' "\n"
      '   --uim scales text & controls fluidly between phones (small/short/landscape) and desktop. */' "\n"
      'let layoutQueued = false;' "\n"
      'function computeUim(w, h) {' "\n"
      '  const diag = Math.min(w, h);' "\n"
      '  let u = 1;' "\n"
      '  if (diag < 340) u = 0.8;' "\n"
      '  else if (diag < 420) u = 0.86;' "\n"
      '  else if (diag < 520) u = 0.93;' "\n"
      '  else if (diag > 1100) u = 1.1;' "\n"
      '  else if (diag > 820) u = 1.05;' "\n"
      '  if (w > h && h < 420) u *= 0.86;               // landscape phone: reclaim vertical space' "\n"
      '  if (h > w && w < 380) u *= 0.94;               // narrow portrait phone' "\n"
      '  return clamp(u, 0.72, 1.15);' "\n"
      '}' "\n"
      'function layout() {'))

add("P40",
      'layout engine: layoutQueued guard reset',
      (
      'function layout() {' "\n"
      '  const vv = window.visualViewport, w = Math.max(240, (vv ? vv.width : window.innerWidth) | 0), h = Math.max(240, (vv ? vv.height : window.innerHeight) | 0);'),
      (
      'function layout() {' "\n"
      '  layoutQueued = false;' "\n"
      '  const vv = window.visualViewport, w = Math.max(240, (vv ? vv.width : window.innerWidth) | 0), h = Math.max(240, (vv ? vv.height : window.innerHeight) | 0);'))

add("P41",
      'layout(): apply --uim to documentElement',
      (
      "  $('app').style.setProperty('--app-h', h + 'px'); dpr = Math.min(window.devicePixelRatio || 1, 2);" "\n"
      '  if (w !== W || h !== H || cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) {'),
      (
      "  $('app').style.setProperty('--app-h', h + 'px'); dpr = Math.min(window.devicePixelRatio || 1, 2);" "\n"
      "  document.documentElement.style.setProperty('--uim', computeUim(w, h).toFixed(3));" "\n"
      '  if (w !== W || h !== H || cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) {'))

add("P42",
      'layout engine: queueLayout rAF throttle + resize listener',
      (
      "window.addEventListener('resize', () => layout());"),
      (
      'function queueLayout() {' "\n"
      '  if (layoutQueued) return;' "\n"
      '  layoutQueued = true;' "\n"
      '  requestAnimationFrame(() => layout());' "\n"
      '}' "\n"
      "window.addEventListener('resize', queueLayout);"))

add("P43",
      'orientationchange handler -> queueLayout',
      (
      "if (window.visualViewport) window.visualViewport.addEventListener('resize', () => {" "\n"
      '  layout();' "\n"
      "  try { window.dispatchEvent(new Event('resize')); } catch (e) {}"),
      (
      "if (window.visualViewport) window.visualViewport.addEventListener('resize', () => {" "\n"
      '  queueLayout();' "\n"
      "  try { window.dispatchEvent(new Event('resize')); } catch (e) {}"))

add("P44",
      'visibility/second resize site -> queueLayout',
      (
      "window.addEventListener('orientationchange', () => setTimeout(() => {" "\n"
      '  layout();' "\n"
      "  try { window.dispatchEvent(new Event('resize')); } catch (e) {}"),
      (
      "window.addEventListener('orientationchange', () => setTimeout(() => {" "\n"
      '  queueLayout();' "\n"
      "  try { window.dispatchEvent(new Event('resize')); } catch (e) {}"))

add("P45",
      'ResizeObserver on dock/hud (setInterval fallback)',
      (
      '}, 80));' "\n"
      ''),
      (
      '}, 80));' "\n"
      "if (typeof ResizeObserver !== 'undefined') {" "\n"
      '  const ro = new ResizeObserver(() => queueLayout());' "\n"
      "  try { ro.observe($('dock')); ro.observe($('hud')); } catch (e) {}" "\n"
      '} else {' "\n"
      "  setInterval(() => { const dk = $('dock'); if (dk && (dk.classList.contains('away') ? 0 : dk.offsetHeight) !== dockH) queueLayout(); }, 500);" "\n"
      '}' "\n"
      ''))

add("P46",
      'GAME_VERSION -> 1.9.0',
      (
      "const GAME_VERSION = '1.8.0';"),
      (
      "const GAME_VERSION = '1.9.0';"))

add_span("P29",
      '''DEBUG FIX: remove superseded V1_2 duplicate sanitizeGoatBody/pruneBehind (dead code)''',
      "/* PATCHED_FREEZE_JUDDER_GUARD_V1_2 */",
      "/* PATCHED_FREEZE_JUDDER_GUARD_V1_3 */",
      "/* PATCHED_FREEZE_JUDDER_GUARD_V1_3 (V1.9.0 debug: removed superseded V1_2 duplicate definitions \u2014 hoisting made them dead code that obscured the live logic below) */")


# ================================================================ VERIFY DATA
# Strings that MUST exist in a fully patched V1.9.0 build.
VERIFY_MARKERS = [
    ("version constant",        "const GAME_VERSION = '1.9.0';"),
    ("debug fix comment",       "V1.9.0 debug: removed superseded V1_2 duplicate definitions"),
    ("Flow window constant",    "const FLOW_WINDOW = 4.5, FLOW_MULTS = [1, 2, 3, 4, 5];"),
    ("flowUp helper",           "function flowUp(b, T) {"),
    ("payFlowBonus helper",     "function payFlowBonus(b, base, m) {"),
    ("Flow GM toggle",          "{ id: 'flow', name: 'Flow Combo chain'"),
    ("MC.flow sync flag",       "MC.flow = !!mv('flow');"),
    ("Flow HUD chip",           "/ FLOW_WINDOW, 0, 1), ftier = flowTierOf(goat.flowN)"),
    ("Flow Rider trophy",       "name: 'Flow Rider'"),
    ("Unbroken Flow trophy",    "name: 'Unbroken Flow'"),
    ("Sky Current zone entry",  "current: { name: 'Sky Current'"),
    ("Sky Current physics",     "if (b.curT > 0.6) { b.curT = 0; flowUp(b, T); }"),
    ("Coin Comet event",        "COIN COMET AHEAD!"),
    ("computeUim layout fn",    "function computeUim(w, h) {"),
    ("ResizeObserver dock hud", "new ResizeObserver(() => queueLayout())"),
    ("adaptive CSS --uim",      "var(--uim"),
    ("landscape media query",   "@media (orientation:landscape) and (max-height:460px)"),
    ("V1.9.0 changelog card",   'cl-tag">V1.9.0'),
    ("manual V1.9.0 section",   "<h4>5. V1.9.0 Features: Flow Combo, Sky Currents &amp; Coin Comet</h4>"),
]

# Strings that MUST NOT exist anymore after patching.
STALE_MARKERS = [
    ("old version constant",        "const GAME_VERSION = '1.8.0';"),
    ("old page title",              "<title>Goat Glider V1.8.0"),
    ("superseded V1_2 debug block", "PATCHED_FREEZE_JUDDER_GUARD_V1_2"),
]


# ================================================================ ENGINE
def find_largest_script(text):
    """Return the largest <script>...</script> block (the game code)."""
    best = ""
    for m in re.finditer(r"<script\b[^>]*>(.*?)</script>", text, re.S | re.I):
        if len(m.group(1)) > len(best):
            best = m.group(1)
    return best


def check_balance(code):
    """Bracket/brace/paren balance of JS code, skipping strings, template
    literals (incl. ${...} interpolations) and comments.
    Returns (brace_delta, paren_delta, bracket_delta) - 0 means balanced."""
    stack = []          # open bracket chars
    template_stack = [] # True while inside a template-literal interpolation
    i, n = 0, len(code)
    state = "code"      # code | line | block | sq | dq | tpl
    while i < n:
        ch = code[i]
        nxt = code[i + 1] if i + 1 < n else ""
        if state == "code":
            if ch == "/" and nxt == "/":
                state = "line"; i += 2; continue
            if ch == "/" and nxt == "*":
                state = "block"; i += 2; continue
            if ch == "'":
                state = "sq"; i += 1; continue
            if ch == '"':
                state = "dq"; i += 1; continue
            if ch == "`":
                state = "tpl"; i += 1; continue
            if ch in "([{":
                stack.append(ch)
            elif ch in ")]}":
                if ch == "}" and template_stack and template_stack[-1]:
                    template_stack.pop()
                    state = "tpl"           # close ${ ... } -> back into template
                elif stack and {"}": "{", ")": "(", "]": "["}[ch] == stack[-1]:
                    stack.pop()
                else:
                    stack.append(ch)        # mismatch - will show as imbalance
            i += 1; continue
        if state == "line":
            if ch == "\n":
                state = "code"
            i += 1; continue
        if state == "block":
            if ch == "*" and nxt == "/":
                state = "code"; i += 2; continue
            i += 1; continue
        if state in ("sq", "dq", "tpl"):
            if ch == "\\":
                i += 2; continue
            if state == "sq" and ch == "'":
                state = "code"
            elif state == "dq" and ch == '"':
                state = "code"
            elif state == "tpl":
                if ch == "`":
                    state = "code"
                elif ch == "$" and nxt == "{":
                    template_stack.append(True)
                    state = "code"
                    i += 2; continue
            i += 1; continue
    counts = {"{": 0, "(": 0, "[": 0}
    for ch in stack:
        if ch in counts:
            counts[ch] += 1
        elif ch in ")}]":
            counts[{"}": "{", ")": "(", "]": "["}[ch]] -= 1
    return counts["{"], counts["("], counts["["]


def apply_patches(text, report, dry):
    """Apply every patch in order. Prints one feedback line per patch."""
    total = len(P)
    print(Fmt.bold("\nAPPLYING " + str(total) + " PATCHES" + ("  (dry run)" if dry else "")))
    print(Fmt.dim("-" * 78))
    for idx, p in enumerate(P, 1):
        pid, desc = p["id"], p["desc"]
        num = Fmt.dim("[%02d/%d]" % (idx, total))
        if "span" in p:
            start, end = p["span"]
            c1, c2 = text.count(start), text.count(end)
            if c1 == 1 and c2 == 1:
                i = text.index(start)
                j = text.index(end) + len(end)
                if i >= j:
                    print(num + " " + Fmt.red("FAIL") + " " + pid + "  " + desc
                          + Fmt.red("  [span markers out of order]"))
                    report.note_fail(pid, "span markers out of order")
                    continue
                if text[i:j] == p["new"]:
                    print(num + " " + Fmt.yellow("SKIP") + " " + pid + "  " + desc
                          + Fmt.dim("  (already applied)"))
                    report.note_skip(pid)
                    continue
                text = text[:i] + p["new"] + text[j:]
                print(num + " " + Fmt.green("PASS") + " " + pid + "  " + desc)
                report.note_pass(pid)
            elif c1 == 0 and p["new"] in text:
                print(num + " " + Fmt.yellow("SKIP") + " " + pid + "  " + desc
                      + Fmt.dim("  (already applied)"))
                report.note_skip(pid)
            else:
                print(num + " " + Fmt.red("FAIL") + " " + pid + "  " + desc
                      + Fmt.red("  [span start x%d / end x%d]" % (c1, c2)))
                report.note_fail(pid, "span start marker x%d, end marker x%d" % (c1, c2))
            continue
        old, new = p["old"], p["new"]
        cnt = text.count(old)
        if cnt == 1:
            if text.replace(old, new, 1) == text or new in text:
                print(num + " " + Fmt.yellow("SKIP") + " " + pid + "  " + desc
                      + Fmt.dim("  (already applied)"))
                report.note_skip(pid)
            else:
                text = text.replace(old, new, 1)
                print(num + " " + Fmt.green("PASS") + " " + pid + "  " + desc)
                report.note_pass(pid)
        elif cnt == 0 and new in text:
            print(num + " " + Fmt.yellow("SKIP") + " " + pid + "  " + desc
                  + Fmt.dim("  (already applied)"))
            report.note_skip(pid)
        elif cnt == 0:
            print(num + " " + Fmt.red("FAIL") + " " + pid + "  " + desc
                  + Fmt.red("  [anchor not found]"))
            report.note_fail(pid, "anchor text not found (and replacement absent)")
        else:
            print(num + " " + Fmt.red("FAIL") + " " + pid + "  " + desc
                  + Fmt.red("  [anchor matches %d times]" % cnt))
            report.note_fail(pid, "anchor text matches %d times (expected 1)" % cnt)
    return text


def verify(text, base_balance=None):
    """Post-patch verification. Returns True when everything checks out."""
    ok = True
    print(Fmt.bold("\nVERIFYING PATCHED BUILD"))
    print(Fmt.dim("-" * 78))
    for label, marker in VERIFY_MARKERS:
        if marker in text:
            print("  " + Fmt.green("OK  ") + label)
        else:
            print("  " + Fmt.red("MISS") + " " + label + Fmt.red("  [" + marker[:60] + "]"))
            ok = False
    for label, marker in STALE_MARKERS:
        if marker in text:
            print("  " + Fmt.red("STALE") + " " + label
                  + Fmt.red("  [still contains: " + marker[:50] + "]"))
            ok = False
        else:
            print("  " + Fmt.green("OK  ") + label + Fmt.dim(" (removed)"))
    code = find_largest_script(text)
    bal = check_balance(code)
    if bal == (0, 0, 0):
        print("  " + Fmt.green("OK  ") + "main script bracket balance "
              + Fmt.dim("(braces, parens, brackets all closed)"))
    elif base_balance is not None and bal == base_balance:
        print("  " + Fmt.green("OK  ") + "main script bracket balance unchanged vs input "
              + Fmt.dim("(pre-existing regex-literal artifacts: braces %+d, parens %+d, brackets %+d)" % bal))
    else:
        print("  " + Fmt.red("WARN") + " main script balance: braces %+d, parens %+d, brackets %+d"
              % bal + Fmt.dim("  (input baseline: %+d/%+d/%+d)" % (base_balance or (0, 0, 0))))
        ok = False
    return ok


# ================================================================ MAIN
def default_output(inp):
    stem = os.path.splitext(os.path.basename(inp))[0]
    stem = re.sub(r"[\s\-_]*1\.8(\.0)?0?$", "", stem).rstrip() or "goat-glider"
    return stem + "-1.9.0.html"


def main():
    ap = argparse.ArgumentParser(
        description="Patch a Goat Glider V1.8.0 single-file HTML build to V1.9.0 "
                    "(debug fixes + Flow Combo + Sky Currents + Coin Comet + adaptive mobile UI).")
    ap.add_argument("input", help="path to the V1.8.0 HTML file")
    ap.add_argument("output", nargs="?", default=None,
                    help="output path (default: <input-base>-1.9.0.html)")
    ap.add_argument("--dry-run", action="store_true",
                    help="apply patches in memory and verify, but write nothing")
    ap.add_argument("--verify-only", action="store_true",
                    help="only run the V1.9.0 verification markers on the input file")
    ap.add_argument("--no-color", action="store_true", help="disable colored output")
    args = ap.parse_args()
    if args.no_color:
        Fmt.enabled = False

    t0 = time.time()
    print(Fmt.bold("=" * 78))
    print(Fmt.bold("  GOAT GLIDER PATCHER  V1.8.0 -> V1.9.0"))
    print(Fmt.bold("=" * 78))

    if not os.path.isfile(args.input):
        print(Fmt.red("ERROR: input file not found: " + args.input))
        return 1
    with open(args.input, "r", encoding="utf-8", newline="") as f:
        raw = f.read()
    had_crlf = "\r\n" in raw
    text = raw.replace("\r\n", "\n").replace("\r", "")
    print(Fmt.dim("  input: " + ("CRLF" if had_crlf else "LF") + " line endings - patching in LF, "
          + ("restoring CRLF" if had_crlf else "keeping LF") + " on write"))
    base_balance = check_balance(find_largest_script(text))

    is_190 = "const GAME_VERSION = '1.9.0';" in text
    is_180 = "const GAME_VERSION = '1.8.0';" in text
    if args.verify_only:
        ok = verify(text, base_balance)
        print(Fmt.bold("=" * 78))
        print(("  VERIFY-ONLY RESULT: " + (Fmt.green("PASS") if ok else Fmt.red("FAIL")))
              + Fmt.dim("  (%.2fs)" % (time.time() - t0)))
        return 0 if ok else 1
    if not is_180 and not is_190:
        print(Fmt.red("ERROR: input does not look like a Goat Glider V1.8.0 or V1.9.0 build "
                      "(no known GAME_VERSION constant found). Aborting."))
        return 1
    if is_190:
        print(Fmt.yellow("  NOTE: input already contains GAME_VERSION '1.9.0' - "
                         "running in idempotent mode (all patches should SKIP)."))

    report = Report()
    text = apply_patches(text, report, args.dry_run)
    print(report.summary())

    out_path = args.output or os.path.join(
        os.path.dirname(os.path.abspath(args.input)), default_output(args.input))
    if report.failed:
        print(Fmt.red("  Patch failures detected - output file NOT written."))
        return 1
    if not text.endswith("\n"):
        text += "\n"
        print(Fmt.dim("  normalized trailing newline at end of file"))
    ok = verify(text, base_balance)
    if not ok:
        print(Fmt.red("  Verification FAILED - output file NOT written."))
        return 1

    if had_crlf:
        text = text.replace("\n", "\r\n")
    if args.dry_run:
        print(Fmt.yellow("  DRY RUN: no file written. Would write: " + out_path))
    else:
        with open(out_path, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        print(Fmt.green("  WROTE " + out_path + "  (" + str(len(text.encode('utf-8'))) + " bytes)"))
    print(Fmt.dim("  done in %.2fs" % (time.time() - t0)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
