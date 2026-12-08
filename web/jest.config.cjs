module.exports = {
  testEnvironment: 'jsdom',
  testMatch: ['<rootDir>/src/**/*.test.ts'],
  moduleFileExtensions: ['ts', 'js', 'json', 'vue'],
  moduleNameMapper: { '^@/(.*)$': '<rootDir>/src/$1', '\\.(css|scss)$': '<rootDir>/jest.style-stub.cjs' },
  transform: {
    '^.+\\.ts$': ['ts-jest', { diagnostics: false, tsconfig: { module: 'commonjs', moduleResolution: 'node', target: 'ES2022', esModuleInterop: true, isolatedModules: true, verbatimModuleSyntax: false } }],
    // <style lang="scss"> 는 변환에서 제외한다(스타일은 테스트 대상이 아님)
    '^.+\\.vue$': ['@vue/vue3-jest', { experimentalCSSCompile: false }],
  },
}
