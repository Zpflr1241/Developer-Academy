## 문제
영수증 한 줄을 출력하는 프로그램이 두 파일로 나뉘어 있다. `util/Receipt.java`는 글자를 만들고 가격을 계산하는 static 메서드를 가진 클래스이고, `app/Main.java`는 입력을 읽어 `Receipt`의 메서드를 호출해 결과를 출력하는 시작점이다. 두 파일이 서로의 클래스를 찾고 `app.Main`으로 실행될 수 있게 패키지 선언과 import를 맞추고 메서드 호출을 작성한다.

이 문제는 메서드를 정의하지 않는다. `Receipt` 안의 `static` 메서드 두 개는 이미 완성되어 있으니 주어진 그대로 사용한다. 메서드 정의 문법의 정식 설명은 J05이고 `price / 10`의 정수 나눗셈 규칙은 J02이다. `Receipt`의 메서드 본문은 수정하지 않는다.

## 요구사항
1. `util/Receipt.java`의 첫 문장은 `package util;`이다.
2. `app/Main.java`의 첫 문장은 `package app;`이다. 플랫폼은 진입점이 `app/Main.java`이면 디렉터리 경로를 패키지로 보고 `java -cp out/main app.Main`으로 실행한다. 선언이 디렉터리와 다르면 클래스를 찾지 못하고 실행에 실패한다.
3. `Main`은 `util` 패키지의 `Receipt`를 사용한다. `import util.Receipt;`를 쓰거나 `util.Receipt.line(...)`처럼 정규화된 이름을 써도 된다.
4. 표준 입력에서 품목 이름(`String`)과 가격(`int`)을 읽는다. 시작 코드의 `Scanner` 부분은 그대로 사용한다.
5. 첫 번째 줄에는 `Receipt.line(item, price)`가 돌려준 문자열을 그대로 출력한다.
6. 두 번째 줄에는 `세금 포함: `(콜론 뒤에 공백 하나), `Receipt.withTax(price)`가 돌려준 값, `원`을 이어서 출력한다. 예: `세금 포함: 4950원`
7. 두 줄 외에 아무것도 출력하지 않는다.
8. 정적 검사(`static_checks`)로 다음을 확인한다. 테스트를 모두 통과해도 하나라도 어기면 통과하지 못한다.
   - `app/Main.java`에 `package app;`, `util/Receipt.java`에 `package util;`이 있다.
   - `app/Main.java`가 `Receipt.line(...)`과 `Receipt.withTax(...)`를 호출한다(`util.Receipt.line(...)`처럼 정규화된 이름으로 호출해도 된다). 두 메서드를 부르지 않고 `Main`에서 같은 문자열과 값을 직접 만들어 출력하면 통과하지 못한다.

## 입출력 형식
- 입력: 품목 이름(공백이 없는 한 단어, 길이 1~20)과 가격(0 이상 1,000,000 이하의 정수)이 공백 또는 줄바꿈으로 구분되어 주어진다.
- 출력: 정확히 두 줄.

## 예시
입력
```
americano 4500
```
출력
```
americano : 4500원
세금 포함: 4950원
```

입력
```
pen 1999
```
출력
```
pen : 1999원
세금 포함: 2198원
```

## 제약 조건
- 편집 대상은 `app/Main.java`와 `util/Receipt.java` 두 파일이다. 파일의 위치와 이름은 바꾸지 않는다.
- 이 문제에서 요구하는 문법은 `package`, `import`, static 메서드 호출, `System.out.println`이다. 조건문, 반복문, 새 메서드 정의는 필요하지 않다.
- 시작 코드는 컴파일되지만 `Main`에 `package app;`이 없어 실행하면 `app.Main`을 찾지 못한다. 이것이 의도한 미완성 상태다.

## 채점 방식
공개 테스트는 대표 입력(영문 품목, 한글 품목, 세금이 정확히 나누어떨어지지 않는 가격)으로, 평가 테스트는 가격 0, 세금이 0원으로 버려지는 작은 가격, 최댓값, 이름과 가격이 다른 줄에 있는 입력, 불규칙한 공백으로 출력을 줄 단위로 비교한다(줄 끝 공백과 끝의 빈 줄은 무시한다). 정적 검사는 두 파일의 `package` 선언과 `Main`의 `Receipt.line`, `Receipt.withTax` 호출을 확인한다.
