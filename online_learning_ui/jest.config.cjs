/** @type {import('ts-jest').JestConfigWithTsJest} */
module.exports = {
  preset: "ts-jest",
  testEnvironment: "jsdom",
  transform: {
    "^.+\\.(ts|tsx)$": [
      "ts-jest",
      {
        tsconfig: "tsconfig.app.json", 
      },
    ],
  },
  moduleNameMapper: {
  "\\.(css|scss|sass)$": "identity-obj-proxy",
  "^@/(.*)$": "<rootDir>/src/$1",
  "\\.(jpg|jpeg|png|gif|webp|svg)$": "<rootDir>/__mocks__/fileMock.js"
  },
  setupFilesAfterEnv: ["<rootDir>/src/setupTests.ts"],
  transformIgnorePatterns: [
    "node_modules/(?!(@mui|@testing-library|react-router-dom)/)",
  ],
};
