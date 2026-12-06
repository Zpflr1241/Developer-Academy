---
id: J04-L03
unit: J04
title: 다차원 배열과 Arrays 유틸리티
order: 3
summary: 배열의 배열로서의 2차원 배열과 가변 길이 행의 메모리 구조, 행·열 순회, Arrays.toString, deepToString, equals, fill, sort의 계약과 주의점을 정리한다.
objectives:
  - 2차원 배열이 "배열을 원소로 가진 배열"임을 스택·힙 그림으로 설명한다
  - new int[r][c]와 new int[r][]의 차이를 구분하고 가변 길이 행을 만들어 순회한다
  - Arrays.toString, deepToString, equals, deepEquals, fill, sort의 동작과 계약을 구분해 사용한다
  - Arrays.fill로 행을 채울 때 생기는 행 공유 결함을 진단하고 수정한다
prerequisites: [J04-L02]
estimated_minutes: 50
related_exercises: [J04-E06]
examples: [J04-L03-X01, J04-L03-X02, J04-L03-X03, J04-L03-X04]
references:
  - {title: "The Java Language Specification, Java SE 17, Chapter 10. Arrays", url: "https://docs.oracle.com/javase/specs/jls/se17/html/jls-10.html"}
  - {title: "The Java Language Specification, Java SE 17, Chapter 15. Expressions", url: "https://docs.oracle.com/javase/specs/jls/se17/html/jls-15.html"}
  - {title: "The Java Tutorials: Arrays", url: "https://docs.oracle.com/javase/tutorial/java/nutsandbolts/arrays.html"}
  - {title: "Java SE 17 API: java.util.Arrays", url: "https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/Arrays.html"}
  - {title: "Java SE 17 API: NullPointerException", url: "https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/NullPointerException.html"}
version: 1.0.0
status: published
---

## 학습 목표

이 강의를 마치면 다음을 할 수 있다.

- 2차원 배열이 "배열을 원소로 가진 배열"이며 행마다 별도의 힙 객체라는 점을 그림으로 설명한다.
- `new int[r][c]`와 `new int[r][]`의 차이를 구분하고, 행마다 길이가 다른 배열을 만들어 순회한다.
- `Arrays.toString`, `deepToString`, `equals`, `deepEquals`, `fill`, `sort`의 동작과 계약을 구분해 사용한다.
- `Arrays.fill`로 행을 채울 때 모든 행이 같은 배열을 공유하는 결함을 진단하고 고친다.

## 선수 지식

- [배열의 선언, 생성, 순회](lesson:J04-L01): 배열 생성, 기본값, `length`, 인덱스 범위 검사.
- [참조와 메모리 구조: 별칭과 복사](lesson:J04-L02): 참조 변수와 힙 객체, 별칭, 얕은 복사. 이 강의의 거의 모든 현상(행 공유, 안쪽 배열의 `null`)은 그 개념의 적용이다.
- J03의 중첩 반복. 행·열 순회는 이중 `for`이다.

이 강의에서 쓰는 `StringBuilder`는 [J04-L05](lesson:J04-L05)에서 다룬다. 예제에서는 출력을 한 줄로 모으기 위해 주어진 형태 그대로 사용한다.

## 개념과 배경

### 정의

Java에는 다차원 배열이라는 별도의 타입이 없다. `int[][]`는 "`int[]`를 원소로 가진 배열"이다. 즉 2차원 배열은 바깥 배열 하나와, 바깥 배열의 각 원소가 가리키는 행 배열들로 이루어진 구조이다. JLS 10장은 배열의 원소 타입이 다시 배열 타입일 수 있다고 규정하며, 이것이 "배열의 배열" 모델의 근거이다. 3차원 이상도 같은 방식으로 한 겹씩 쌓인다.

이 모델에서 바로 따라 나오는 사실이 있다.

- `grid.length`는 행의 개수이고, `grid[i].length`는 i번째 행의 길이이다.
- `grid[i]`는 `int[]` 타입의 식이다. 변수에 담으면 행의 별칭이 된다.
- 행마다 길이가 달라도 된다(가변 길이 배열, jagged array).
- 행 자체가 `null`일 수 있다.

### 존재 이유

격자(지도, 이미지, 보드), 표(학생 x 과목), 행렬처럼 두 축으로 접근하는 데이터가 많다. 1차원 배열에 `row * width + col`로 직접 인덱스를 계산해도 되지만 코드가 읽기 어렵고 실수하기 쉽다. 배열의 배열이라는 구조는 새로운 타입 규칙 없이 기존 배열 개념을 재귀적으로 적용해 `grid[r][c]` 문법을 제공한다. 행 길이를 따로 둘 수 있어서 삼각형 모양이나 인접 리스트 같은 비정방형 데이터도 담는다. 대가는 행마다 객체이므로 메모리가 한 덩어리가 아니고 객체 개수가 늘며, 앞 강의에서 다룬 별칭 문제를 한 겹 더 신경 써야 한다는 점이다.

`java.util.Arrays`는 배열을 위한 정적 메서드 모음이다. 배열 자체는 `toString`, `equals`가 내용 기준으로 재정의되어 있지 않고 정렬이나 채우기 기능도 없으므로 이 클래스가 대신한다. 이 유틸리티들은 모두 "원소 타입별 오버로드"와 "한 겹까지만 처리하는지 재귀적으로 처리하는지"라는 두 축으로 이해하면 외우기 쉽다.

## 문법과 사용법

### 생성

```java
int[][] grid = new int[2][3];              // 2행 3열, 모든 원소 0. 행 배열 2개가 함께 만들어진다
int[][] tri = new int[4][];                // 바깥 배열만 생성. 각 행은 null
tri[0] = new int[1];                       // 행은 필요할 때 직접 만든다
int[][] table = {{1, 2, 3}, {4, 5}, {6}};   // 초기화 식: 행마다 길이가 다르다
```

`new int[2][3]`은 편의 문법이다. 실제로는 바깥 배열 1개와 행 배열 2개, 총 3개의 객체를 만든다. `new int[2][]`처럼 뒤쪽 차원을 비우면 바깥 배열만 만들어지고 원소는 참조 타입의 기본값인 `null`이다. 앞 차원은 반드시 지정해야 하며 `new int[][3]`은 문법 오류이다.

### 접근과 길이

```java
grid[1][2] = 5;            // 1행 2열에 쓰기
int rows = grid.length;    // 행 수
int cols = grid[0].length; // 0행의 열 수 (행마다 다를 수 있다)
int[] row = grid[1];       // 1행 배열 자체. 별칭이다
```

`grid[1][2]`는 `(grid[1])[2]`이다. 두 단계의 인덱스 접근이고, 각 단계에서 범위 검사가 따로 일어난다. 앞 단계의 결과가 `null`이면 뒤 단계에서 `NullPointerException`이 발생한다.

### 순회

```java
for (int r = 0; r < grid.length; r++) {
    for (int c = 0; c < grid[r].length; c++) {   // 행마다 길이를 다시 읽는다
        sum += grid[r][c];
    }
}

for (int[] row : grid) {          // 행을 하나씩
    for (int v : row) {           // 원소를 하나씩
        sum += v;
    }
}
```

안쪽 반복의 상한을 `grid[0].length`로 고정하면 정방형일 때만 맞다. 가변 길이일 수 있는 코드는 `grid[r].length`를 쓴다. 향상된 `for`의 반복 변수는 복사본이라는 [L01의 규칙](lesson:J04-L01)이 여기서도 적용된다. `int[] row`에는 행 참조의 복사본이 들어 있어서 `row[0] = 1`은 실제 행을 바꾸지만(같은 객체), `row = new int[3]`은 바깥 배열을 바꾸지 못한다.

### Arrays 유틸리티

| 메서드 | 하는 일 | 주의점 |
|---|---|---|
| `Arrays.toString(a)` | 1차원 배열을 `[1, 2, 3]` 형태 문자열로 | 배열이 `null`이면 `"null"`을 돌려준다. 2차원 배열에 쓰면 행의 `[I@해시코드`가 나온다 |
| `Arrays.deepToString(a)` | 중첩 배열을 재귀적으로 문자열로 | 원소 타입이 `Object[]`인 배열용 |
| `Arrays.equals(a, b)` | 길이와 같은 위치 원소가 같은지 | 원소 비교에 `==`(기본형) 또는 `equals`(참조형)를 쓴다. 한 겹만 비교한다 |
| `Arrays.deepEquals(a, b)` | 중첩 배열을 재귀적으로 비교 | |
| `Arrays.fill(a, v)` | 모든 원소를 v로 | `fill(a, from, to, v)`로 구간 지정. `to`는 포함하지 않는다 |
| `Arrays.sort(a)` | 오름차순 정렬 | 원본을 제자리에서 바꾼다. 반환값이 없다 |
| `Arrays.sort(a, from, to)` | 구간만 정렬 | `from` 포함, `to` 미포함 |
| `Arrays.binarySearch(a, key)` | 이진 탐색 | 정렬된 배열에서만 유효. 못 찾으면 `-(삽입 위치) - 1` |

`Arrays.fill`과 `sort`는 원본을 바꾸는 메서드이고, 복사본이 필요하면 [앞 강의](lesson:J04-L02)의 `copyOf`로 먼저 복사한다. 각 메서드는 기본형 타입별 오버로드를 가지며(`int[]`, `long[]`, `double[]`, ...) 참조형은 `Object[]` 계열이다.

## 동작 원리

### 배열의 배열 구조

`int[][] grid = new int[2][3]; grid[1][2] = 5;` 실행 후의 메모리는 다음과 같다.

```mermaid
flowchart LR
  subgraph Stack["스택: main 프레임"]
    G["grid (참조)"]
  end
  subgraph Heap["힙"]
    subgraph Outer["바깥 배열: int[][], length = 2"]
      O0["[0] (참조)"]
      O1["[1] (참조)"]
    end
    subgraph Row0["행 배열 int[], length = 3"]
      A0["0"]
      A1["0"]
      A2["0"]
    end
    subgraph Row1["행 배열 int[], length = 3"]
      B0["0"]
      B1["0"]
      B2["5"]
    end
  end
  G --> Outer
  O0 --> Row0
  O1 --> Row1
```

스택에는 참조 변수 `grid` 하나뿐이다. 힙에는 객체가 세 개 있다. 바깥 배열의 원소는 `int`가 아니라 `int[]` 참조이다. `grid[1][2] = 5`는 두 단계로 실행된다. 먼저 `grid[1]`로 바깥 배열의 1번 원소(참조)를 읽어 행 배열에 도달하고, 그 행 배열의 2번 원소에 5를 쓴다. 바이트코드로는 `aaload`(참조 배열에서 원소 로드) 후 `iastore`(int 배열에 저장)가 이어진다. 각 단계에서 [L01](lesson:J04-L01)의 범위 검사가 따로 수행된다.

`new int[3][]`로 만들면 힙에 바깥 배열 하나만 있고 세 원소는 모두 `null`이다. 이후 `tri[r] = new int[r + 1]`처럼 행마다 다른 길이의 배열을 대입하면 가변 길이 구조가 된다. 이 구조에서 행들은 서로 독립된 객체이다.

행 객체가 바깥 배열과 별도라는 점은 명세가 정한 구조이다. 반면 행들이 메모리상 가까이 놓이는지, 어떤 순서로 놓이는지는 구현 세부사항이며 JVM이 보장하지 않는다. 같은 행의 원소는 한 객체 안에서 연속되므로 행 우선(`grid[r][c]`에서 `c`가 안쪽 반복) 순회가 일반적으로 열 우선 순회보다 캐시 친화적이라는 관찰은 HotSpot 같은 일반적 구현에서의 경험 법칙일 뿐이다. 코드의 정확성은 어느 순서든 같다.

### 행 공유: Arrays.fill의 함정

`Arrays.fill(shared, new int[2])`는 인자 식 `new int[2]`를 **한 번** 평가해 배열 하나를 만들고, 그 참조를 바깥 배열의 모든 칸에 채운다. 결과는 모든 행이 같은 객체를 가리키는 구조이다.

```mermaid
flowchart LR
  subgraph Stack["스택: main 프레임"]
    S["shared (참조)"]
  end
  subgraph Heap["힙"]
    subgraph Outer["바깥 배열: length = 3"]
      O0["[0]"]
      O1["[1]"]
      O2["[2]"]
    end
    ROW["행 배열 하나: 0, 8"]
  end
  S --> Outer
  O0 --> ROW
  O1 --> ROW
  O2 --> ROW
```

그래서 `shared[0][1] = 8`이 세 행 모두에서 보인다. 원인은 L02의 별칭이고 `Arrays.fill`은 계약대로 동작한 것이다. 행마다 독립된 배열이 필요하면 반복문 안에서 `new`를 실행해야 한다.

### Arrays 메서드의 계약

**toString과 deepToString.** `Arrays.toString(int[])`는 원소를 `, `로 구분해 대괄호로 감싼다. 원소가 참조 타입이면 각 원소의 `toString`을 호출하는데, 원소가 배열이면 배열의 `toString`은 타입 코드와 해시코드가 붙은 문자열(`[I@1b6d3586` 같은 형태. 해시코드는 실행마다 달라질 수 있다)이므로 내용이 보이지 않는다. `deepToString`은 원소가 배열이면 재귀적으로 내용을 펼친다. 자기 자신을 포함하는 순환 구조는 `[...]`로 표시한다. 원소가 `null`인 행은 `null`로 출력된다.

**equals와 deepEquals.** `Arrays.equals(int[][] a, int[][] b)`는 원소를 `Object.equals`로 비교한다. 행은 `int[]` 객체이고 `int[]`의 `equals`는 참조 비교이므로, 내용이 같은 행이라도 서로 다른 객체이면 `false`이다. 행 내용까지 비교하려면 `deepEquals`를 쓴다. `equals`에 `null`을 전달하면 둘 다 `null`일 때만 `true`이다.

**fill.** 채우는 값은 한 번 평가된다. 구간 버전은 `from`이 포함, `to`가 미포함이며 구간이 배열 범위를 벗어나면 `ArrayIndexOutOfBoundsException`, `from > to`이면 `IllegalArgumentException`이다.

**sort.** 기본형 배열의 `sort`는 오름차순으로 제자리 정렬한다. 기본형에서는 같은 값을 구별할 수 없으므로 정렬의 안정성은 문제가 되지 않는다. 내부 알고리즘(JDK 17에서는 dual-pivot quicksort 계열)은 구현 세부사항이어서 명세에 기대지 않는다. 계약은 "결과가 오름차순"과 "제자리 정렬"이다. 참조 타입 `Object[]` 정렬은 안정성이 명세로 보장된다. 원소가 `Comparable`이 아니면 `ClassCastException`이 발생하며, 예를 들어 `int[][]`에 `Arrays.sort(grid)`를 호출하면 행(`int[]`)이 `Comparable`이 아니어서 실패한다. 행을 어떤 기준으로 정렬할지 지정하는 방법(Comparator)은 이후 단원에서 다룬다.

**binarySearch.** 정렬되지 않은 배열에서는 결과가 정의되지 않는다. 찾으면 인덱스를, 못 찾으면 `-(삽입 위치) - 1`을 돌려준다. 예를 들어 `{1, 3, 5}`에서 4를 찾으면 삽입 위치가 2이므로 `-3`이다. 음수 반환을 "못 찾음"으로 처리하고 인덱스로 쓰지 않는 습관이 필요하다.

## 실행 예제

{{example:J04-L03-X01}}

`new int[2][3]`에서 `grid.length`는 행 수 2, `grid[0].length`는 열 수 3이다. 삼각형 예제는 `new int[4][]`로 바깥 배열만 만든 뒤 `tri[r] = new int[r + 1]`로 행 길이를 1, 2, 3, 4로 다르게 만든다. 안쪽 반복의 상한이 `tri[r].length`이므로 행마다 반복 횟수가 다르다. 출력은 파스칼의 삼각형이고, `tri[r - 1][c - 1] + tri[r - 1][c]`는 이전 행의 인접한 두 원소를 더한다. `c == 0` 또는 `c == r`이면 이전 행을 참조하지 않으므로 인덱스 오류가 없다. 이 조건이 경계를 지키는 불변식이다. 마지막의 `int[] last = tri[3]`은 행의 별칭이어서 `last[0] = 9`가 `tri[3][0]`을 9로 바꾼다. 행이 독립 객체이고 `tri[3]`이 그 객체의 참조라는 모델을 그대로 확인해 준다.

{{example:J04-L03-X02}}

`Arrays.sort`는 반환값 없이 `nums`를 제자리에서 `[1, 3, 5, 9]`로 만든다. `Arrays.fill`은 모든 원소를 7로 채운다. 2차원 배열 `p`에 `Arrays.toString`을 쓰면 행이 `[I@...` 형태로 나오므로 이 예제는 해시코드 부분을 출력하지 않고 접두사가 `[[I@`로 시작하는지만 확인했다. 해시코드는 실행마다 달라질 수 있기 때문이다. `deepToString`은 `[[1, 2], [3]]`로 내용을 펼친다. `p`와 `q`는 내용이 같지만 행이 서로 다른 객체이므로 `equals`는 `false`, `deepEquals`는 `true`이다. 마지막 `binarySearch`는 정렬된 `nums`에서 9의 인덱스 3을 찾는다. 정렬 전의 배열에 호출하면 결과를 믿을 수 없다.

{{example:J04-L03-X03}}

첫 부분의 출력이 `[[0, 8], [0, 8], [0, 8]]`이다. `shared[0][1]`만 바꿨는데 세 행이 모두 바뀐 이유는 `shared[0] == shared[2]`가 `true`, 즉 행이 하나뿐이기 때문이다. 두 번째 방법에서는 반복문이 `new int[2]`를 행마다 실행하므로 `[[0, 8], [0, 0], [0, 0]]`이 된다. `Arrays.fill`의 결함이 아니라, "값 한 번 평가"라는 계약과 "참조를 채운다"는 사실이 만드는 결과이다. 격자 DP 테이블이나 게임 보드를 만들 때 자주 만나는 실수이다.

## 오류 예제

{{example:J04-L03-X04}}

`new int[3][]`은 행 개수는 3으로 정했지만 행 배열은 만들지 않았다. `rows = 3`이 출력된 뒤, `grid[0][0] = 1`에서 다음 예외로 종료된다.

```
Exception in thread "main" java.lang.NullPointerException: Cannot store to int array because "<local1>[0]" is null
	at Main.main(Main.java:5)
```

메시지는 "`<local1>[0]`이 `null`이라서 int 배열에 쓸 수 없다"는 뜻이다. `<local1>`은 지역 변수 `grid`를 번호로 표시한 것이고 `[0]`은 바깥 배열의 0번 원소, 즉 아직 만들어지지 않은 행이다. 이 문구와 변수 표기는 JDK 구현에 속한다. `grid[0]`이라는 첫 단계는 범위 안이므로 성공했고, 거기서 얻은 `null`에 두 번째 단계 접근을 해서 실패했다. 범위 오류(`ArrayIndexOutOfBoundsException`)가 아니라 `null` 참조 오류라는 점이 중요하다. 수정은 사용 전에 `grid[0] = new int[2];`로 행을 만들거나, 처음부터 `new int[3][2]`로 모든 행을 함께 만드는 것이다. 행 길이가 행마다 다를 때만 `new int[3][]` 후 반복문으로 행을 만든다.

## 흔한 오해와 실패 원인

**오해 1. "2차원 배열은 하나의 연속된 표이다."**
C의 2차원 배열과 달리 Java의 `int[][]`는 바깥 배열과 행 배열들로 이루어진 구조이다. 행이 서로 독립 객체라는 것이 명세이고, 행의 메모리 배치는 보장되지 않는다. 이 구조를 모르면 행 공유, `null` 행, 가변 길이 같은 현상을 설명할 수 없다.

**오해 2. "모든 행의 길이는 같다."**
`new int[r][c]`로 만들 때만 균일하다. 초기화 식, `new int[r][]` 후 대입, 행 교체로 길이는 달라진다. 반복 상한에 `grid[0].length`를 고정하면 가변 길이 입력에서 `ArrayIndexOutOfBoundsException`이 난다.

**오해 3. "`Arrays.toString`으로 2차원 배열의 내용을 볼 수 있다."**
한 겹만 처리하므로 행은 `[I@해시코드`로 나온다. 2차원 이상은 `deepToString`이다.

**오해 4. "`Arrays.equals`는 2차원 배열의 내용을 비교한다."**
행을 `Object.equals`(참조 비교)로 비교하므로 내용이 같아도 `false`일 수 있다. `deepEquals`를 쓴다. 이 결과는 테스트 코드에서도 자주 틀린다.

**오해 5. "`Arrays.fill(grid, new int[c])`로 격자를 초기화할 수 있다."**
모든 행이 한 배열을 공유한다. 행마다 `new`가 필요하다. 반대로 1차원 기본형 배열에는 `fill(a, 7)`이 안전하다. 기본형 값은 복사되기 때문이다.

**오해 6. "`Arrays.sort`는 정렬된 새 배열을 돌려준다."**
반환값이 `void`이고 원본이 바뀐다. 원본을 보존해야 하면 복사한 뒤 정렬한다. 반환값을 쓰려고 `int[] sorted = Arrays.sort(a);`를 쓰면 컴파일 오류이다.

**오해 7. "`binarySearch`는 아무 배열에서나 동작한다."**
정렬되어 있어야 결과가 정의된다. 정렬 전제를 지키지 않으면 오류 없이 틀린 값을 돌려줄 수 있어 발견이 어렵다.

**실패 원인 점검 순서.** 2차원 배열 오류는 예외 타입으로 갈래를 나눈다. `ArrayIndexOutOfBoundsException`이면 어느 단계(행 인덱스 또는 열 인덱스)에서 났는지 메시지의 길이로 판단한다. 메시지의 길이가 행 수와 같으면 행 인덱스, 해당 행의 길이와 같으면 열 인덱스 문제이다. `NullPointerException`이면 행이 만들어졌는지를 의심한다. 값이 예상치 않게 여러 곳에서 동시에 바뀌면 행 공유를 의심하고 `grid[0] == grid[1]`을 출력해 본다.

## 실무 적용과 한계

2차원 배열은 격자 탐색(미로, 보드 게임), 동적 계획법의 표, 이미지 픽셀, 간단한 행렬 계산에서 쓴다. 알고리즘 문제에서 해 온 방식 그대로 쓸 수 있지만, 입력의 행 길이가 가변일 수 있는 실무 데이터(CSV를 읽은 행 등)에서는 균일성을 가정한 코드가 실패한다. 행마다 `length`를 읽는 습관이 안전하다.

`Arrays` 유틸리티는 업무 코드와 테스트 코드 양쪽에서 매일 쓰인다. 단위 테스트에서 배열 결과를 검증할 때 `assertArrayEquals`가 내부적으로 깊은 비교를 하는 것도 같은 원리이다(JUnit은 이후 단원에서 다룬다). 로그에 배열을 남길 때는 `Arrays.toString`/`deepToString`을 쓰고 `println(array)`를 쓰지 않는다.

한계로는 첫째, 행이 객체이므로 큰 격자를 많은 작은 행으로 만들면 객체 헤더 등의 오버헤드가 커진다(헤더의 크기는 JVM 구현에 따르며 HotSpot에서는 일반적으로 12~16바이트 정도로 알려져 있으나 보장되지 않는다). 아주 큰 균일 격자에서 성능이 중요하면 `int[rows * cols]` 한 배열에 인덱스 계산으로 담는 방식도 쓴다. 둘째, 크기를 바꿀 수 없다. 셋째, 깊은 복사와 깊은 비교를 직접 챙겨야 한다. 개수가 변하는 행 구조는 컬렉션 단원의 `List`로 표현하는 편이 보통 낫다. 넷째, `Arrays.sort`의 알고리즘이나 성능 특성은 JDK 버전에 따라 달라질 수 있으므로 계약만 의존한다. 다음 강의들에서 [문자열](lesson:J04-L04)을 다루지만, 문자열 내부도 문자 배열이라는 관점이 이 강의의 지식과 이어진다.

## 자기 설명 확인 문제

**Q1.** `int[][] grid = new int[2][3];`가 힙에 만드는 객체는 몇 개이며 각각 무엇인가? `grid[1][2]`는 어떤 단계로 평가되는가?

<details><summary>모범 설명 보기</summary>

객체는 세 개이다. 원소가 `int[]` 참조인 길이 2의 바깥 배열 하나와, 길이 3의 `int[]` 행 배열 둘이다. `grid[1][2]`는 먼저 `grid[1]`로 바깥 배열의 1번 원소(행 참조)를 읽고, 그 행 배열의 2번 원소에 접근한다. 각 단계에서 인덱스 범위를 따로 검사하고, 첫 단계의 결과가 `null`이면 둘째 단계에서 `NullPointerException`이 발생한다.

</details>

**Q2.** `new int[3][]`로 만든 뒤 `grid[0][0] = 1`이 실패하는 이유와 예외의 종류를 설명하라. `new int[3][2]`는 왜 괜찮은가?

<details><summary>모범 설명 보기</summary>

`new int[3][]`는 바깥 배열만 만들고 각 원소(행 참조)는 참조 타입의 기본값 `null`이다. `grid[0]`은 범위 안이라 성공하지만 그 결과가 `null`이어서 거기에 원소를 쓰려는 순간 `NullPointerException`이 발생한다. 인덱스 범위 문제가 아니라 행이 없는 문제이다. `new int[3][2]`는 행 배열 3개를 바깥 배열과 함께 만들어 각 칸에 채워 주므로 행이 `null`이 아니다.

</details>

**Q3.** `Arrays.fill(grid, new int[2]);` 후 `grid[0][1] = 8;`을 하면 모든 행의 1열이 8이 되는 이유는? 어떻게 고치는가?

<details><summary>모범 설명 보기</summary>

`new int[2]`는 인자 식이므로 `fill` 호출 전에 한 번만 평가되어 배열 객체 하나가 만들어진다. `fill`은 그 참조를 모든 칸에 채우므로 모든 행이 같은 객체의 별칭이 된다. 하나를 바꾸면 모두 바뀐 것으로 보인다. `fill`은 계약대로 동작했고 문제는 별칭이다. 반복문 안에서 `grid[r] = new int[2];`처럼 행마다 새 배열을 만들어 대입하면 독립된 행이 된다.

</details>

**Q4.** 내용이 같은 두 `int[][]`에 `Arrays.equals`는 `false`, `deepEquals`는 `true`를 돌려줄 수 있는 이유를 설명하라.

<details><summary>모범 설명 보기</summary>

`Arrays.equals(Object[], Object[])`는 한 겹만 비교하며 원소를 `equals`로 비교한다. `int[][]`의 원소는 행 배열이고, 배열의 `equals`는 `Object`에서 물려받은 참조 비교이다. 행이 서로 다른 객체이면 내용이 같아도 `false`이다. `deepEquals`는 원소가 배열이면 재귀적으로 내용을 비교하므로 `true`가 된다.

</details>

**Q5.** `Arrays.sort`의 계약에서 믿어도 되는 것과 믿으면 안 되는 것을 하나씩 말하라. `binarySearch`를 정렬 전 배열에 쓰면 왜 위험한가?

<details><summary>모범 설명 보기</summary>

믿어도 되는 것은 호출 후 배열이 오름차순이 되고 원본이 제자리에서 바뀐다는 점이다. 믿으면 안 되는 것은 내부 알고리즘과 성능 특성이며 JDK 버전에 따라 달라질 수 있다. `binarySearch`는 배열이 정렬되어 있다는 전제로 중간 원소와 비교하며 범위를 절반씩 줄인다. 정렬되지 않은 배열에서는 결과가 명세상 정의되지 않으며, 예외 없이 틀린 인덱스나 음수를 돌려줄 수 있어 오류를 발견하기 어렵다.

</details>

## 관련 실습

- [J04-E06 누적 합으로 구간 합 질의 처리](exercise:J04-E06): 누적 합 배열을 설계해 다수의 구간 합 질의를 질의당 상수 시간에 처리한다. 인덱스 경계(배열 길이와 구간 끝점)와 합의 오버플로를 함께 신경 써야 하는 문제이다.

이 문제는 입력 배열 하나에서 누적 합이라는 보조 배열을 새로 만들어 쓴다. 배열을 새로 만들어 "계산된 값을 담는 보조 구조"로 쓰는 방식과 경계 검증 습관은 이 강의와 앞의 두 강의가 쌓은 기반 위에 있다. 풀기 전에 빈 입력과 구간 길이 1을 손으로 추적해 보고, 결과 배열의 길이를 어떻게 정할지 먼저 정한다.

## 참고 자료

- [The Java Language Specification, Java SE 17, Chapter 10. Arrays](https://docs.oracle.com/javase/specs/jls/se17/html/jls-10.html): 배열의 배열, 배열 초기화 식, 접근 규칙.
- [The Java Language Specification, Java SE 17, Chapter 15. Expressions](https://docs.oracle.com/javase/specs/jls/se17/html/jls-15.html): 다차원 배열 생성 식의 평가 규칙.
- [The Java Tutorials: Arrays](https://docs.oracle.com/javase/tutorial/java/nutsandbolts/arrays.html): 다차원 배열과 `Arrays` 클래스 사용 예.
- [Java SE 17 API: java.util.Arrays](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/Arrays.html): `toString`, `deepToString`, `equals`, `deepEquals`, `fill`, `sort`, `binarySearch`의 계약.
- [Java SE 17 API: NullPointerException](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/NullPointerException.html)
