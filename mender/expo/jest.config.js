// Every test runs twice: as an iPhone and as an Android phone.
const babel = require('jest-expo/jest-preset').transform['\\.[jt]sx?$'][1].configFile;
const phone = (platform) => {
  const { transform, watchPlugins, ...rest } = require(`jest-expo/${platform}/jest-preset`);
  return { ...rest, rootDir: __dirname, transform: Object.fromEntries(Object.entries(transform).map(([k, v]) => [k, Array.isArray(v) && v[0] === 'babel-jest' ? ['babel-jest', { ...v[1], configFile: babel }] : v])) };
};
module.exports = { projects: [phone('ios'), phone('android')] };
