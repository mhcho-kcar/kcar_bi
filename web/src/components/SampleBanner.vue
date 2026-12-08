<template>
  <div class="sample-banner" role="note">
    <strong>'샘플' 배지가 붙은 값은 화면 확인용 임시 값</strong>이며 실제 데이터가 아닙니다. 실제 값은 출처와 기준일이
    있는 것만 입력하고, 원문 대조 전 값은 메모에 [확인 필요]로 표시합니다.
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/tokens' as *;

.sample-banner {
  background: $color-warn-bg;
  color: $color-warn-text;
  border-bottom: 1px solid $color-warn-border;
  padding: $space-2 $space-4;
  text-align: center;
  font-size: $font-size-small;
}
</style>
