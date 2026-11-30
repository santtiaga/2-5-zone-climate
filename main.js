'use strict';

/**
 * 2-5 Zone Climate
 *
 * Bootstrap UI only. This build observes climate-related SOME/IP status
 * interfaces and displays the raw reported state. It does not write signals,
 * call Tasu methods, open diagnostic sessions or actuate IHKA.
 *
 * The MGU App Kit runtime is supplied by the pinned upstream build workflow:
 * kit/runtime/* is packaged as ./kit/* by its build.py.
 */
const mgu = require('./kit/mgu');
const G = require('./kit/gauges');
const { withAlpha } = require('./kit/canvas');
const { ClimateState } = require('./climate_state');
const { grabCatalog, DEFAULT_SOURCE } = require('./catalog_grabber');
const { temperatureTickPolygons } = require('./climate_scale_geometry');

const W = 1600, H = 520;
const PAGES = ['Climate', 'IHKA status', 'System', 'Catalog', 'SOME/IP explorer'];
const SIGNALS = {
    master: 'de.bmw.infotainment.climate.climatemaster.ClimateMaster',
    climate: 'de.bmw.infotainment.climate.Climate',
    climate2: 'de.bmw.infotainment.climate.Climate2'
};
const SIGNAL_LABELS = {
    master: 'ClimateMaster',
    climate: 'Climate',
    climate2: 'Climate2'
};

mgu.run({
    async start(ctx) {
        const { ui, log, signals } = ctx;
        const state = new ClimateState();
        let page = 0;
        const signalStates = { master: 'waiting', climate: 'waiting', climate2: 'waiting' };
        const signalErrors = Object.create(null);
        let catalogResult = null;
        let catalogBusy = false;
        let catalogAnalysis = null;

        const watch = (key, iface, handlers) => {
            if (!signals || typeof signals.watch !== 'function') {
                signalStates[key] = 'error';
                signalErrors[key] = 'SOME/IP signal API unavailable';
                return;
            }

            const wrapped = Object.create(null);
            Object.keys(handlers).forEach((field) => {
                wrapped[field] = (value) => {
                    signalStates[key] = 'live';
                    handlers[field](value);
                };
            });

            // The kit's watch() resolves with { error, available, ... } on
            // setup failures; it does not necessarily reject its promise.
            Promise.resolve(signals.watch(iface, '1', wrapped, log)).then((sub) => {
                if (sub && sub.error) {
                    signalStates[key] = 'error';
                    signalErrors[key] = sub.error;
                    log.warn('climate signals ' + iface + ': ' + sub.error);
                } else if (signalStates[key] !== 'live') {
                    signalStates[key] = sub && sub.available ? 'available' : 'waiting';
                }
            }).catch((error) => {
                signalStates[key] = 'error';
                signalErrors[key] = String(error && error.message || error);
                log.warn('climate signals ' + iface + ': ' + signalErrors[key]);
            });
        };

        watch('master', SIGNALS.master, {
            statusClimateSystemOn: (v) => state.update('climateSystem', v),
            statusAirCondAC: (v) => state.update('airConditioning', v),
            statusAirCondMaxAC: (v) => state.update('maxAirConditioning', v),
            statusTemperature: (v) => state.update('zoneTemperatureSetpoints', v)
        });
        watch('climate', SIGNALS.climate, {
            statusSeatHeatingDR: (v) => state.update('seatHeatingDriver', v),
            statusSeatHeatingDRR: (v) => state.update('seatHeatingDriverRear', v),
            statusSeatHeatingPS: (v) => state.update('seatHeatingPassenger', v),
            statusSeatHeatingPSR: (v) => state.update('seatHeatingPassengerRear', v)
        });
        watch('climate2', SIGNALS.climate2, {
            statusTemperatureInside: (v) => state.update('cabinTemperature', v),
            statusACFrontFunctions: (v) => state.update('acFrontFunctions', v),
            statusACFront: (v) => state.update('acFront', v),
            statusAirConditionDRStatus: (v) => state.update('blower', v),
            statusActualValuePowerACCompressor: (v) => state.update('compressorPower', v)
        });

        // MGU22 visual tokens: deep blue-black surfaces, cool neutral text and restrained ice-blue accent.
        // This is a consistent app-level skin, not a claim to reproduce BMW's proprietary HMI assets.
        const mgu22Theme = Object.assign({}, ctx.theme(), {
            bg: '#05080d', panelTop: '#1b2632', panelBottom: '#101923',
            panelEdge: '#344351', track: '#26333f', tick: '#718493',
            text: '#f2f6fa', dim: '#9ba9b8', accent: '#79c5ef',
            accent2: '#b0def7', ok: '#69c6a5', warn: '#e7b66e',
            crit: '#ef6c70', hot: '#e45a61', cold: '#4da9e8', sel: '#79c5ef',
            stripes: ['#79c5ef']
        });

        function drawPanel(cv, t, title) {
            const x = 24, y = 44, w = 1552, h = 468;
            cv.gradientRect(x, y, w, h, [
                [0, withAlpha('#c6d9e9', 0.075)],
                [1, withAlpha('#8097ad', 0.025)]
            ]);
            cv.fillRect(x, y, w, 1, withAlpha('#d7e8f4', 0.2));
            cv.fillRect(x, y + h - 1, w, 1, withAlpha('#d7e8f4', 0.12));
            cv.fillRect(x, y, 1, h, withAlpha('#d7e8f4', 0.12));
            cv.fillRect(x + w - 1, y, 1, h, withAlpha('#d7e8f4', 0.12));
            cv.quad([[x, y], [x + 176, y], [x + 166, y + 4], [x, y + 4]], t.accent2);
            cv.quad([[x + w - 210, y + h], [x + w, y + h - 72], [x + w, y + h], [x + w - 150, y + h]], withAlpha('#a8c9df', 0.035));
            if (title) cv.text(String(title), x + 18, y + 42, 26, t.text, { font: 'bold' });
        }

        // Shared MGU22 component primitives. Keep geometry and state semantics
        // consistent across the vehicle-facing screen and diagnostic pages.
        function drawSectionLabel(cv, t, x, y, label) {
            cv.text(String(label).toUpperCase(), x, y, 15, t.dim,
                { font: 'bold', spacing: 1.1 });
        }

        function drawStatusPill(cv, t, x, y, width, label, status) {
            const colour = status === 'live' || status === 'available' ? t.ok :
                status === 'error' ? t.crit :
                status === 'warning' ? t.warn : t.dim;
            cv.roundRect(x, y, width, 30, 5, withAlpha(colour, 0.13));
            cv.fillRect(x, y, 2, 30, colour);
            cv.text(String(label).toUpperCase(), x + 12, y + 20, 15, colour,
                { font: 'bold', spacing: 0.8 });
        }

        function drawDataRow(cv, t, x, y, width, label, value, valueColour) {
            cv.text(String(label), x, y, 16, t.dim);
            cv.text(String(value), x + Math.round(width * 0.44), y, 17,
                valueColour || t.text);
            cv.fillRect(x, y + 8, width, 1, withAlpha(t.tick, 0.2));
        }

        function drawMetric(cv, t, x, y, label, value, unit) {
            drawSectionLabel(cv, t, x, y, label);
            cv.text(String(value), x, y + 58, 38, t.text);
            if (unit) cv.text(String(unit), x + 2, y + 82, 15, t.dim);
        }

        function drawNotice(cv, t, x, y, label, status) {
            const colour = status === 'error' ? t.crit :
                status === 'warning' ? t.warn : t.dim;
            cv.fillRect(x, y - 16, 3, 24, colour);
            cv.text(String(label), x + 14, y, 16, colour);
        }

        function drawRear(cv, t) {
            drawPanel(cv, t, 'Climate');

            // Primary content: one clearly dominant rear-zone area.
            drawSectionLabel(cv, t, 64, 130, 'Rear zone');
            cv.text('Temperature scale · visual preview', 64, 174, 23, t.text);

            // Keep the existing segmented scale geometry untouched in this pass.
            const left = 112, right = 1010, y = 264;
            const TEMP_MIN = 16, TEMP_MAX = 28, TEMP_STEP = 0.5;
            const positions = Math.round((TEMP_MAX - TEMP_MIN) / TEMP_STEP) + 1;
            const totalWidth = right - left;
            const marks = temperatureTickPolygons({
                left, right, top: y, count: positions, gap: 1, height: 3, skew: 3
            });
            marks.forEach((points) => cv.quad(points, '#92999f'));
            cv.fillRect(left, y + 3, totalWidth, 1, '#151b21');

            const markerX = (left + right) / 2;
            const markerTop = y - 8;
            const markerWidth = 32;
            const markerHeight = 12;
            for (let row = 0; row < markerHeight; row++) {
                const inset = Math.min(row, Math.floor((markerWidth - 1) / 2));
                cv.fillRect(markerX - markerWidth / 2 + inset, markerTop + row,
                    markerWidth - inset * 2, 1, '#f1f2f3');
            }
            cv.fillRect(markerX - 1, markerTop + 2, 2, 7, '#697078');
            cv.fillRect(left - 24, y - 1, 22, 6, '#0876c7');
            cv.fillRect(right + 2, y - 1, 22, 6, '#e01e38');

            // Secondary information column: provider availability and raw,
            // un-decoded setpoint payload. No assumed units or write controls.
            cv.fillRect(1080, 124, 1, 286, withAlpha(t.tick, 0.28));
            drawSectionLabel(cv, t, 1120, 132, 'Zone data');
            const masterStatus = signalStates.master || 'waiting';
            const masterLabel = masterStatus === 'live' ? 'LIVE' :
                masterStatus === 'available' ? 'AVAILABLE' :
                masterStatus === 'error' ? 'ERROR' : 'WAITING';
            drawStatusPill(cv, t, 1120, 150, 360, 'ClimateMaster · ' + masterLabel, masterStatus);

            drawSectionLabel(cv, t, 1120, 222, 'Reported temperature setpoints');
            const setpointEntry = state.entries().find((entry) => entry.key === 'zoneTemperatureSetpoints');
            const setpointValue = setpointEntry ? setpointEntry.value : 'Waiting for data';
            cv.text(setpointValue.length > 39 ? setpointValue.slice(0, 36) + '…' : setpointValue,
                1120, 258, 18, setpointEntry ? t.text : t.dim);
            cv.text('Raw payload · decoding not validated', 1120, 286, 14, t.dim);

            drawSectionLabel(cv, t, 1120, 342, 'Interface mode');
            drawStatusPill(cv, t, 1120, 360, 170, 'Read only', 'waiting');
            drawNotice(cv, t, 64, 465,
                'Read-only preview · no temperature changes or actuator commands are sent',
                'warning');
        }

        function drawStatus(cv, t) {
            drawPanel(cv, t, 'Climate status');

            // Provider availability is kept separate from the values below:
            // a subscribed interface does not imply that every field is live.
            Object.keys(SIGNALS).forEach((key, index) => {
                const x = 64 + index * 496;
                const status = signalStates[key];
                const label = status === 'live' ? 'LIVE' :
                    status === 'available' ? 'AVAILABLE' :
                    status === 'error' ? 'ERROR' : 'WAITING';
                drawSectionLabel(cv, t, x, 112, SIGNAL_LABELS[key]);
                drawStatusPill(cv, t, x, 126, 440, label, status);
            });

            const entries = state.entries();
            const valueFor = (key) => {
                const item = entries.find((entry) => entry.key === key);
                if (!item) return null;
                return item.value.length > 54 ? item.value.slice(0, 51) + '…' : item.value;
            };
            const groups = [
                { x: 64, y: 205, width: 690, title: 'Climate operation',
                    keys: ['climateSystem', 'airConditioning', 'maxAirConditioning'] },
                { x: 824, y: 205, width: 690, title: 'Zone & cabin',
                    keys: ['zoneTemperatureSetpoints', 'cabinTemperature'] },
                { x: 824, y: 310, width: 690, title: 'Air delivery & compressor',
                    keys: ['acFront', 'acFrontFunctions', 'blower', 'compressorPower'] },
                { x: 64, y: 335, width: 690, title: 'Seat comfort',
                    keys: ['seatHeatingDriver', 'seatHeatingDriverRear',
                        'seatHeatingPassenger', 'seatHeatingPassengerRear'] }
            ];
            groups.forEach((group) => {
                drawSectionLabel(cv, t, group.x, group.y, group.title);
                const present = group.keys.filter((key) => valueFor(key) !== null);
                if (!present.length) {
                    cv.text('No values received', group.x, group.y + 32, 16, t.dim);
                } else {
                    present.forEach((key, index) => {
                        const label = entries.find((entry) => entry.key === key).label;
                        drawDataRow(cv, t, group.x, group.y + 31 + index * 25,
                            group.width, label, valueFor(key));
                    });
                }
            });

            const errors = Object.keys(signalErrors).map((key) =>
                SIGNAL_LABELS[key] + ': ' + signalErrors[key]);
            if (errors.length) {
                drawNotice(cv, t, 64, 486,
                    'Provider setup warning: ' + errors.join(' | '), 'warning');
            } else {
                drawNotice(cv, t, 64, 486,
                    'Read-only status · raw values grouped by function · no actuator commands',
                    'neutral');
            }
        }

        function drawSomeipExplorer(cv, t) {
            drawPanel(cv, t, 'SOME/IP catalog explorer');
            if (!catalogAnalysis) {
                cv.text('No interpreted catalog yet.', 64, 150, 28, t.dim);
                cv.text('Open Catalog grabber and capture someip-interfaces.json first.', 64, 198, 21, t.dim);
                cv.text('The explorer is schema-tolerant: it reports raw keys, paths and identifiers.', 64, 244, 19, t.dim);
                return;
            }
            const s = catalogAnalysis.stats;
            drawSectionLabel(cv, t, 64, 112, 'JSON structure');
            drawMetric(cv, t, 64, 126, 'Objects', s.objects, '');
            drawMetric(cv, t, 270, 126, 'Arrays', s.arrays, '');
            drawMetric(cv, t, 476, 126, 'Values', s.scalarValues, '');
            drawMetric(cv, t, 682, 126, 'Depth', s.maxDepth, '');
            drawStatusPill(cv, t, 930, 126, 300, 'Candidate records: ' + catalogAnalysis.recordCount, 'available');
            cv.text('COMMON KEYS', 64, 230, 17, t.dim, { font: 'bold' });
            const keys = catalogAnalysis.commonKeys.slice(0, 10).map(x => x.key + ' (' + x.count + ')').join('   ·   ');
            cv.text(keys.slice(0, 135), 64, 264, 17, t.text);
            cv.text('DISCOVERED OBJECTS', 64, 312, 17, t.dim, { font: 'bold' });
            catalogAnalysis.records.slice(0, 5).forEach((r, i) => {
                const ids = r.identifiers.map(x => x.key + '=' + x.value).join(', ');
                cv.text((i + 1) + '. ' + String(r.label).slice(0, 52) + '  ' + (ids || r.path).slice(0, 100), 64, 348 + i * 28, 16, t.text);
            });
            cv.text('Generic structural interpretation · IDs and semantics are not assumed or written to the vehicle.', 64, 486, 16, t.warn);
        }

        function drawAbout(cv, t) {
            drawPanel(cv, t, 'System information');
            cv.text('2-5 Zone Climate', 64, 145, 38, t.text, { font: 'bold' });
            cv.text('Initial target: G31 LCI 520d MHEV · IHKA4 / IHKA_G05', 64, 202, 24, t.dim);
            cv.text('Build 0.1.5 · OEM tick geometry and climate research', 64, 246, 22, t.dim);
            cv.text('Next: map verified rear-zone state and controller interfaces.', 64, 322, 22, t.text);
            cv.text('Diagnostic candidate A122 / selector 0x17 remains unvalidated.', 64, 366, 21, t.warn);
        }

        function drawCatalogGrabber(cv, t) {
            drawPanel(cv, t, 'SOME/IP catalog');
            cv.text('SYSTEM FILE', 64, 116, 18, t.dim, { font: 'bold', spacing: 1 });
            cv.text(DEFAULT_SOURCE, 64, 154, 23, t.text);
            cv.text('The original file is copied unchanged into this app data directory.', 64, 202, 20, t.dim);
            if (catalogBusy) {
                cv.text('Reading and validating catalog…', 64, 282, 27, t.accent);
            } else if (!catalogResult) {
                cv.text('Not captured yet. Press “Grab catalog” to start.', 64, 282, 25, t.dim);
            } else if (catalogResult.error) {
                drawStatusPill(cv, t, 64, 230, 180, 'Grab failed', 'error');
                cv.text(catalogResult.error.slice(0, 130), 64, 316, 20, t.warn);
                cv.text('Check file permissions and the source path on the head unit.', 64, 366, 19, t.dim);
            } else {
                drawStatusPill(cv, t, 64, 230, 260, 'Capture successful', 'available');
                cv.text('Size: ' + catalogResult.bytes + ' bytes', 64, 304, 21, t.text);
                cv.text('Top-level entries: ' + catalogResult.rootEntries, 64, 340, 21, t.text);
                cv.text('SHA-256: ' + catalogResult.sha256.slice(0, 32) + '…', 64, 376, 18, t.dim);
                cv.text('Saved: ' + catalogResult.outputPath, 64, 418, 17, t.text);
                cv.text('Metadata: ' + catalogResult.metadataPath, 64, 450, 17, t.dim);
            }
            drawNotice(cv, t, 64, 486, 'Read-only operation · no system file is changed', 'neutral');
        }

        async function runCatalogGrab() {
            if (catalogBusy) return;
            catalogBusy = true;
            catalogResult = null;
            await render();
            try {
                catalogResult = grabCatalog({ destDir: ctx.dataDir, sourcePath: DEFAULT_SOURCE });
                log.info('SOME/IP catalog copied: ' + catalogResult.bytes + ' bytes, sha256=' + catalogResult.sha256);
            } catch (error) {
                catalogResult = { error: String(error && error.message || error) };
                log.warn('SOME/IP catalog grab failed: ' + catalogResult.error);
            } finally {
                catalogBusy = false;
                await render();
            }
        }

        async function render() {
            const theme = mgu22Theme;
            const cv = ctx.canvas(W, H).clear(theme.bg);
            if (page === 0) drawRear(cv, theme);
            else if (page === 1) drawStatus(cv, theme);
            else if (page === 2) drawAbout(cv, theme);
            else if (page === 3) drawCatalogGrabber(cv, theme);
            else drawSomeipExplorer(cv, theme);
            G.frame(cv, theme, PAGES, page);
            await ui.image('MAIN_GFX', cv);
        }

        function setPage(next) {
            page = (next + PAGES.length) % PAGES.length;
            ui.text('BTN_PAGE', 'Next page');
            ui.text('BTN_PAGE_PREV', 'Previous page');
            return render();
        }

        ui.onClick('BTN_PAGE', () => setPage(page + 1));
        ui.onClick('BTN_PAGE_PREV', () => setPage(page - 1));
        ui.onClick('BTN_GRAB_CATALOG', runCatalogGrab);
        ctx.onTab((index) => { if (index !== page) setPage(index); });
        ctx.loop('MAIN', 4, render);
        render().then(() => log.info('2-5 Zone Climate 0.1.5 ready (read-only)'))
            .catch((error) => log.warn('first render: ' + (error && error.message || error)));
    }
});
