## M1: 둘레에서 세로를 한 번만 더한다

어떤 코드인가: `2 * width + height`처럼 괄호 없이 쓴다. 곱셈이 먼저 계산되어 가로만 두 배가 된다.

어떤 테스트에서 드러나는가: `perimeter_of_3_by_5`에서 `left: 11`, `right: 16`으로 실패한다. 평가 테스트 `perimeter_of_large_rectangle`도 실패한다.

왜 틀렸는가: 요구사항 1의 둘레는 `2 * (width + height)`다. 연산자 우선순위에 따라 괄호가 없으면 곱셈이 덧셈보다 먼저 계산된다.

어떻게 고치는가: `(width + height)`를 괄호로 묶는다.

## M2: 뺄셈의 순서가 바뀐다

어떤 코드인가: `elapsed_seconds - total_seconds`로 인자 순서를 바꿔 쓴다.

어떤 테스트에서 드러나는가: `remaining_after_30_of_100`에서 `left: -70`, `right: 70`으로 실패한다. 평가 테스트 `remaining_when_nothing_elapsed`도 실패한다.

왜 틀렸는가: 요구사항 2는 전체에서 지난 시간을 뺀 값을 요구한다. 뺄셈은 교환법칙이 성립하지 않는다.

어떻게 고치는가: `total_seconds - elapsed_seconds`로 쓴다.

## M3: 평균을 올림으로 계산한다

어떤 코드인가: `(a + b + 1) / 2`로 써서 합이 홀수일 때 올림이 된다. 짝수 합에서는 정답과 같다.

어떤 테스트에서 드러나는가: 공개 테스트 `average_of_10_and_20`은 합이 30(짝수)이라 통과한다. 평가 테스트 `average_drops_fraction_for_odd_sum`에서 `left: 4`, `right: 3`으로, `average_of_zero_and_one_is_zero`에서 `left: 1`, `right: 0`으로 실패한다.

왜 틀렸는가: 요구사항 3은 소수점 이하를 버린다고 정했다. 공개 테스트가 통과해도 홀수 합 같은 경계에서 틀릴 수 있다.

어떻게 고치는가: 덧셈 없이 `(a + b) / 2`로 쓴다.

## M4: 9 / 5를 먼저 계산한다

어떤 코드인가: `celsius * (9 / 5) + 32`로 써서 괄호 안의 정수 나눗셈이 먼저 계산된다. `9 / 5`는 1이 되어 `celsius + 32`와 같아진다.

어떤 테스트에서 드러나는가: `boiling_point_in_fahrenheit`에서 `left: 132`, `right: 212`로 실패한다. 평가 테스트 `fahrenheit_drops_fraction_after_multiplying`, `fahrenheit_of_upper_bound`도 실패한다.

왜 틀렸는가: 요구사항 4는 곱한 뒤에 나누도록 정했다. 정수 나눗셈은 몫만 남기므로 `9 / 5`는 1.8이 아니라 1이다.

어떻게 고치는가: 괄호 없이 `celsius * 9 / 5 + 32`로 써서 왼쪽부터 곱하고 나눈다.

## M5: 두 수를 각각 2로 나눈 뒤 더한다

어떤 코드인가: `a / 2 + b / 2`로 써서 나눗셈을 두 번 한다. 수학에서는 `(a + b) / 2`와 같은 식이지만 정수 나눗셈은 나눌 때마다 소수점 이하를 버린다.

어떤 테스트에서 드러나는가: 공개 테스트 `average_of_10_and_20`은 두 수가 모두 짝수라 통과한다. 둘 중 하나만 홀수인 `average_drops_fraction_for_odd_sum`, `average_of_zero_and_one_is_zero`, `average_of_large_values`도 우연히 통과한다. 두 수가 모두 홀수인 평가 테스트 `average_of_two_odd_values_divides_the_sum`에서 `left: 5`, `right: 6`으로 실패한다.

왜 틀렸는가: 요구사항 3은 합 `a + b`를 2로 나눈다고 정했다. 각각 나누면 5와 7에서 버려진 0.5가 두 번 사라져 1이 모자란다.

어떻게 고치는가: 합을 괄호로 묶어 먼저 구한 뒤 한 번만 나눈다. `(a + b) / 2`.
