## 오답 1: 점으로 끝난 입력을 수락한다 (M1)
**코드**: `is_accepting`이 `INTEGER | POINT | FRACTION`을 `true`로 돌려준다.
**드러나는 테스트**: `accepts_rejects_dot_without_digits_on_both_sides`(`"5."`가 수락된다), `is_accepting_only_integer_and_fraction`(`POINT`가 수락 상태로 나온다).
**왜 틀렸나**: 요구사항 3번은 점 뒤에 숫자가 하나 이상 있어야 한다고 정한다. `POINT`는 "점을 읽었지만 소수부 숫자는 아직 없는" 상태이므로 입력이 거기서 끝나면 거부해야 한다.
**고치기**: 수락 상태를 `INTEGER`와 `FRACTION` 둘로만 한다.

## 오답 2: 숫자 뒤에서도 부호를 허용한다 (M2)
**코드**: `(INTEGER, SIGN) => INTEGER` 갈래가 추가되어 있다.
**드러나는 테스트**: `accepts_sign_only_once_at_front`(`"1-2"`, `"5+"`), `next_state_integer_row`, `accepts_error_never_recovers`(`"1+2"`).
**왜 틀렸나**: 요구사항 1번에서 부호는 맨 앞에만 올 수 있다. 정수부에 들어선 뒤의 부호는 문법에 없는 조합이므로 `ERROR`여야 한다.
**고치기**: `INTEGER`에서 허용하는 조합은 숫자와 점뿐이다. 그 밖은 `_ => ERROR`에 맡긴다.

## 오답 3: 점을 두 번 허용한다 (M3)
**코드**: `(FRACTION, DOT) => POINT` 갈래가 있어 소수부 뒤에서 다시 점을 받는다.
**드러나는 테스트**: 공개 테스트 `rejects_obviously_invalid_text`(`"1.2.3"`), `accepts_rejects_second_dot`, `next_state_point_and_fraction_rows`.
**왜 틀렸나**: 요구사항 3번이 점은 한 번만 쓸 수 있다고 정한다. 소수부 뒤의 점은 `ERROR`다.
**고치기**: `FRACTION`에서는 숫자만 `FRACTION`으로 이어 가게 한다.

## 오답 4: 오류에서 빠져나온다 (M4)
**코드**: `(ERROR, DIGIT) => INTEGER` 갈래가 있어 오류 뒤에 숫자가 오면 정상 상태로 돌아간다.
**드러나는 테스트**: 공개 테스트 `rejects_obviously_invalid_text`(`"1.2.3"`에서 두 번째 점 뒤의 `3`), `accepts_error_never_recovers`(`"a1"`, `"+a5"`), `next_state_error_is_absorbing`.
**왜 틀렸나**: 요구사항 6번은 `ERROR`가 어떤 글자를 읽어도 `ERROR`에 머문다고 정한다. 한 글자라도 문법을 어기면 뒷부분이 올바른 숫자여도 전체는 거부다.
**고치기**: `ERROR`에서 나가는 갈래를 두지 않는다. 허용 조합에 없으면 `_ => ERROR`로 떨어진다.

## 오답 5: 숫자 범위의 끝을 빠뜨린다 (M5)
**코드**: `classify`가 `'0'..='8'`을 `DIGIT`으로 분류한다.
**드러나는 테스트**: `classify_range_boundaries_and_non_ascii`(`'9'`가 `OTHER`로 나온다), `accepts_leading_zeros_and_long_digit_runs`(`9`가 든 긴 숫자열).
**왜 틀렸나**: 요구사항 5번은 `0`~`9`가 모두 `DIGIT`이라고 한다. 범위 패턴의 끝 값을 잘못 적었다. 공개 테스트의 문자열에는 `9`가 없어 평가 테스트에서 드러난다.
**고치기**: `'0'..='9'`로 쓴다. `..=`가 끝 값을 포함한다([R03-L02](lesson:R03-L02)).

## 오답 6: 점으로 시작하는 입력을 수락한다 (M6)
**코드**: `(START, DOT) => POINT` 갈래가 있어 정수부 숫자 없이 점이 먼저 올 수 있다.
**드러나는 테스트**: `accepts_rejects_dot_without_digits_on_both_sides`(`".5"`), `next_state_start_row`(`(START, DOT)`이 `ERROR`가 아니다).
**왜 틀렸나**: 요구사항 3번에서 점 양쪽에 숫자가 있어야 한다. 점 앞의 숫자가 없는 `.5`는 거부다.
**고치기**: `START`에서 허용하는 종류는 부호와 숫자뿐이다.

## 오답 7: 부호를 연달아 허용한다 (M7)
**코드**: `(SIGNED, SIGN) => SIGNED` 갈래가 있어 `+-5`, `--1`을 받는다.
**드러나는 테스트**: `accepts_sign_only_once_at_front`(`"+-5"`, `"--1"`), `next_state_signed_row`.
**왜 틀렸나**: 요구사항 1번이 부호는 하나만 허용한다고 정한다. `SIGNED`에서 허용하는 것은 숫자뿐이다.
**고치기**: `SIGNED`의 허용 조합을 `(SIGNED, DIGIT)` 하나로 둔다.
