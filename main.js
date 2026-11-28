'use strict';

/**
 * 2-5 Zone Climate
 *
 * Bootstrap UI only. This first implementation observes the climate-related
 * SOME/IP status interfaces and displays the raw reported state. It does not
 * write signals, call Tasu methods, open diagnostic sessions or actuate IHKA.
 *
 * The normal rear-zone controls and IHKA diagnostics will be added only after
 * their command interfaces and read-back behavior are verified on the target car.
 */
const mgu = require('./kit/mgu');
const G = require('./kit/gauges');
const { withAlpha } = require('./kit/canvas');
const { ClimateState } = require('./climate/state');

const W = 1600, H = 520;
const PAGES = ['Rear climate', 'IHKA status', 'About'];
const SIGNALS = {
    master: 'de.bmw.infotainment.climate.climatemaster.ClimateMaster',
    climate: 'de.bmw.infotainment.climate.Climate',
    climate2: 'de.bmw.infotainment.climate.Climate2'
};

mgu.run({
    async start(ctx) {
        const { ui, log, signals } = ctx;
        const state = new ClimateState();
        let page = 0;
        let signalError = null;

        const watch = (iface, handlers) => {
            if (!signals || typeof signals.watch !== 'function') {
                signalError = 'SOME/IP signal API unavailable';
                return;
            }
            Promise.resolve(signals.watch(iface, '1', handlers, log)).catch((e) => {
                signalError = String(e && e.message || e);
                log.warn('climate signals ' + iface + ': ' + signalError);
            });
        };

        watch(SIGNALS.master, {
            statusClimateSystemOn: (v) => state.update('climateSystem', v),
            statusAirCondAC: (v) => state.update('airConditioning', v)
        });
        watch(SIGNALS.climate, {
            statusSeatHeatingDR: (v) => state.update('seatHeatingDriver', v),
            statusSeatHeatingDRR: (v) => state.update('seatHeatingDriverRear', v),
            statusSeatHeatingPS: (v) => state.update('seatHeatingPassenger', v),
            statusSeatHeatingPSR: (v) => state.update('seatHeatingPassengerRear', v)
        });
        watch(SIGNALS.climate2, {
            statusACFront: (v) => state.update('acFront', v),
            statusAirConditionDRStatus: (v) => state.update('blower', v),
            statusActualValuePowerACCompressor: (v) => state.update('compressorPower', v)
        });

        function drawStatus(cv, t, x, y, label, value) {
            cv.text(label, x, y, 20, t.dim, { font: 'bold', spacing: 0.6 });
            cv.text(value, x, y + 38, 27, t.text, { font: 'num' });
        }

        function drawRear(cv, t) {
            G.panel(cv, t, 24, 44, 1552, 468, 'Rear climate');
            cv.text('REAR ZONE', 64, 115, 22, t.dim, { font: 'bold', spacing: 1.2 });
            cv.text('--.-°', 64, 245, 86, t.text, { font: 'num' });
            cv.text('Temperature control not connected yet', 68, 294, 24, t.dim);
            cv.text('16°', 68, 365, 22, t.dim);
            cv.fillRect(130, 350, 620, 3, withAlpha(t.tick, 0.65));
            cv.text('28°', 760, 365, 22, t.dim, { align: 'right' });
            cv.roundRect(1000, 130, 500, 112, 12, withAlpha(t.panel, 0.8));
            cv.text('SYNC', 1040, 180, 26, t.text, { font: 'bold' });
            cv.text('Status / control will be wired after interface validation', 1040, 218, 19, t.dim);
            cv.text('No commands are sent to the vehicle in this build.', 64, 465, 21, t.warn);
        }

        function drawStatus(cv, t) {
            G.panel(cv, t, 24, 44, 1552, 468, 'IHKA / climate signal monitor');
            const rows = state.entries();
            if (!rows.length) {
                cv.text('Waiting for climate status signals…', 64, 160, 28, t.dim);
            } else {
                rows.slice(0, 10).forEach((r, i) => {
                    const y = 116 + i * 36;
                    cv.text(r.label, 64, y, 19, t.dim);
                    cv.text(r.value, 700, y, 19, t.text);
                    cv.fillRect(64, y + 12, 1460, 1, withAlpha(t.tick, 0.22));
                });
            }
            if (signalError) cv.text('Signal warning: ' + signalError, 64, 476, 18, t.warn);
            cv.text('Read-only monitor · no diagnostic requests or actuator commands', 64, 465, 19, t.dim);
        }

        function drawAbout(cv, t) {
            G.panel(cv, t, 24, 44, 1552, 468, 'About this build');
            cv.text('2-5 Zone Climate', 64, 145, 38, t.text, { font: 'bold' });
            cv.text('Initial target: G31 LCI 520d MHEV · IHKA4 / IHKA_G05', 64, 202, 24, t.dim);
            cv.text('Build 0.1.0 · UI shell and read-only signal observation', 64, 246, 22, t.dim);
            cv.text('Next: map verified rear-zone state and controller interfaces.', 64, 322, 22, t.text);
            cv.text('Diagnostic candidate A122 / selector 0x17 remains unvalidated.', 64, 366, 21, t.warn);
        }

        async function render() {
            const t = ctx.theme();
            const cv = ctx.canvas(W, H).clear(t.bg);
            if (page === 0) drawRear(cv, t);
            else if (page === 1) drawStatus(cv, t);
            else drawAbout(cv, t);
            G.frame(cv, t, PAGES, page);
            await ui.image('MAIN_GFX', cv);
        }

        function setPage(next) {
            page = (next + PAGES.length) % PAGES.length;
            ui.text('BTN_PAGE', 'Next page');
            ui.text('BTN_PREV', 'Previous page');
            return render();
        }

        ui.onClick('BTN_PAGE', () => setPage(page + 1));
        ui.onClick('BTN_PREV', () => setPage(page - 1));
        ctx.onTab((i) => { if (i !== page) setPage(i); });
        ctx.loop('MAIN', 4, render);
        render().then(() => log.info('2-5 Zone Climate 0.1.0 ready (read-only)'))
            .catch((e) => log.warn('first render: ' + (e && e.message || e)));
    }
});
