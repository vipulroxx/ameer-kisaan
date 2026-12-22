// `npm start`. react-scripts 5 is written for webpack-dev-server 4, whose known vulnerabilities are only
// fixed in version 5 (see "overrides" in package.json). Version 5 renamed three options, so translate
// react-scripts' own config here and then run its normal start script.
process.env.NODE_ENV = 'development'; // react-scripts reads this when its config loads
const configPath = require.resolve('react-scripts/config/webpackDevServer.config');

require('react-scripts/config/env');
const createConfig = require(configPath);

require.cache[configPath].exports = (...args) => {
  const { https, onBeforeSetupMiddleware, onAfterSetupMiddleware, ...config } = createConfig(...args);
  return {
    ...config,
    server: https ? { type: 'https', options: https === true ? {} : https } : 'http',
    setupMiddlewares: (middlewares, devServer) => {
      onBeforeSetupMiddleware?.(devServer);
      onAfterSetupMiddleware?.(devServer);
      return middlewares;
    },
  };
};

// Version 5 also renamed close(), which react-scripts calls on Ctrl+C.
const WebpackDevServer = require('webpack-dev-server');
WebpackDevServer.prototype.close = function close(callback) { this.stopCallback(callback); };

require('react-scripts/scripts/start');
