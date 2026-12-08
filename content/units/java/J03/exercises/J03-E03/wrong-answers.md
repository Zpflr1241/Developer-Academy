## 대표 오답

### M1: 정답을 맞힌 뒤에도 계속 읽음
```java
while (sc.hasNextInt()) {   // !solved가 없다
    ...
}
```
맞힌 뒤에도 반복이 이어져 남은 값마다 `UP`이나 `DOWN`이 더 출력된다. 평가 테스트 "정답 뒤에 값이 남은 입력"과 "추측 1000개 중 999번째에 맞히고 값이 하나 남는 입력"에서 기대 출력보다 줄이 많아져 드러난다. 반복 조건에 "아직 못 맞혔다"가 들어가야 한다.

### M2: 시도 횟수가 1 작다
```java
} else if (guess < answer) {
    attempts++;
    ...
```
틀린 추측에서만 횟수를 늘려 정답을 맞힌 추측이 세어지지 않는다. 공개 테스트 "UP/DOWN 판정과 성공"에서 `CORRECT 3`이 `CORRECT 2`로 나와 드러난다. 횟수는 정답 여부와 관계없이 값을 읽을 때마다 늘린다.

### M3: UP과 DOWN의 방향이 반대
```java
} else if (guess > answer) {   // 작을 때 UP이어야 한다
    System.out.println("UP");
```
모든 판정이 거꾸로 나와 공개 테스트 대부분에서 드러난다. `UP`은 "더 큰 수를 불러야 한다"이므로 추측값이 정답보다 작을 때 출력한다.

### M4: 못 맞힌 경우의 FAIL 출력 누락
```java
if (solved) {
    System.out.println("CORRECT " + attempts);
}
```
끝까지 못 맞힌 입력에서 마지막 줄이 없다. 공개 테스트 "끝까지 못 맞히는 경우"와 평가 테스트 `FAIL 0`에서 드러난다. 반복이 끝난 뒤에는 두 종료 이유를 모두 처리해야 한다.

### M5: 입력 끝 검사 누락
```java
while (!solved) {
    int guess = sc.nextInt();   // 읽을 값이 없으면 예외
```
맞히는 입력에서는 정상 동작해 알아채기 어렵지만, 못 맞히는 입력에서는 더 읽을 값이 없는 상태에서 `nextInt()`를 호출해 `NoSuchElementException`으로 종료한다. 공개 테스트 "끝까지 못 맞히는 경우"에서 드러난다. `nextInt()` 전에 `hasNextInt()`로 확인한다.
