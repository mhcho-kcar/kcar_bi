<template>
  <div class="sample-banner" role="note">
    현재 화면의 수치·뉴스는 <strong>화면 확인용 샘플</strong>이며 실제 데이터가 아닙니다. 실제 값은 출처와 기준일이
    확인된 것만 입력합니다.
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.sample-banner {
  background: $color-warn-bg;
  color: $color-warn-text;
  padding: 8px $gap;
  text-align: center;
  font-size: 13px;
}
</style>
