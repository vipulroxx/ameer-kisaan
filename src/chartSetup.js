// Chart.js defaults shared by every chart in the app.
// Registering everything once means no screen can hit a "not a registered
// controller" error, and the phone-sized defaults below apply everywhere.
import { Chart as ChartJS, registerables } from 'chart.js';

ChartJS.register(...registerables);

const narrow = typeof window !== 'undefined' && window.matchMedia
  ? window.matchMedia('(max-width: 600px)').matches
  : false;

ChartJS.defaults.responsive = true;
ChartJS.defaults.resizeDelay = 100;
ChartJS.defaults.font.family = "'Roboto', 'Noto Sans Devanagari', Arial, sans-serif";
ChartJS.defaults.font.size = narrow ? 11 : 12;
ChartJS.defaults.color = '#4f5d52';

// Bar and line charts are 2:1 by default, which leaves them a thin strip on a
// phone. A squarer ratio gives the bars room to read.
if (narrow) ChartJS.defaults.aspectRatio = 1.3;

const legend = ChartJS.defaults.plugins.legend;
legend.position = narrow ? 'bottom' : 'top';
legend.labels.boxWidth = narrow ? 10 : 14;
legend.labels.boxHeight = narrow ? 10 : 12;
legend.labels.padding = narrow ? 8 : 10;

ChartJS.defaults.plugins.tooltip.titleFont = { size: 12 };
ChartJS.defaults.plugins.tooltip.bodyFont = { size: 12 };

// Long category labels: fewer, unrotated-where-possible ticks on phones.
ChartJS.defaults.scale.ticks.autoSkip = true;
ChartJS.defaults.scale.ticks.autoSkipPadding = narrow ? 8 : 4;
ChartJS.defaults.scale.ticks.maxRotation = narrow ? 45 : 50;

export const isNarrowScreen = narrow;
export default ChartJS;
