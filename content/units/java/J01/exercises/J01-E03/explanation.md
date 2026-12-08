## 접근
오류 메시지를 맨 위에서부터 읽고 한 번에 하나씩 고친 뒤 다시 실행한다. 이 문제의 시작 코드에는 서로 다른 종류의 결함이 세 개 있고, javac는 이를 한꺼번에 보여 주지 않는다. 파일의 구문(문법)에 오류가 있으면 javac는 구문 분석 단계에서 멈추고, 이름과 타입을 검사하는 그다음 단계로 넘어가지 않기 때문이다.

## 모범 답안 해설
**1차 실행: 구문 오류 하나만 보인다.** 시작 코드를 실행하면 javac는 구문 분석에서 멈춘다. (실제 출력)

```
src/Main.java:9: error: ')' expected
        System.out.println("이름: " + name;
                                        ^
1 error
```

`^`가 가리키는 `name` 바로 뒤에 닫는 괄호가 빠졌다. `println(` 이 열렸으므로 `name);`으로 고친다. 이 시점에서는 클래스 이름과 선언되지 않은 변수에 대한 메시지가 나오지 않는다. 아직 그 검사 단계에 도달하지 못했기 때문이다.

**2차 실행: 이름 검사 단계의 오류 두 개가 함께 보인다.** 괄호를 고치면 구문 분석을 통과하고 다음 단계의 오류가 나온다.

```
src/Main.java:3: error: class Greeting is public, should be declared in a file named Greeting.java
public class Greeting {
       ^
src/Main.java:10: error: cannot find symbol
        System.out.println("내년 나이: " + nextAge);
                                       ^
  symbol:   variable nextAge
  location: class Greeting
2 errors
```

첫 번째 오류는 public 클래스의 이름이 파일 이름과 달라서다. 플랫폼이 제출 파일을 `Main.java`로 고정하므로 파일 이름을 바꾸지 않고 `public class Main`으로 고친다. 두 번째는 선언되지 않은 변수다. 8번째 줄에서 `nextage`(소문자 a)로 선언했지만 10번째 줄은 `nextAge`(대문자 A)를 쓴다. Java는 대소문자를 구분하므로 두 이름은 다른 변수다. 선언 쪽을 `nextAge`로 맞춘다.

**3차: 클래스 이름만 고친 경우.** 이때 `location:`의 이름이 `class Main`으로 바뀐 채 변수 오류 하나만 남는다.

```
src/Main.java:10: error: cannot find symbol
        System.out.println("내년 나이: " + nextAge);
                                       ^
  symbol:   variable nextAge
  location: class Main
1 error
```

세 가지를 모두 고친 모범 답안은 컴파일되어 `mina 17` 입력에 `이름: mina`와 `내년 나이: 18`을 출력한다. 오류를 고치는 것만으로 끝나지 않고 출력 서식(`이름: ` 뒤 공백, 두 줄의 순서)도 요구사항과 맞아야 테스트를 통과한다.

## 복잡도와 대안
- 변수 오류는 선언 쪽을 `nextAge`로 바꾸거나 사용 쪽을 `nextage`로 바꾸어도 동작은 같다. 어느 쪽이든 두 이름이 글자까지 같으면 된다. 관례상 변수 이름은 `nextAge`처럼 낮은 camelCase를 쓴다.
- 닫는 괄호를 고치는 대신 줄 전체를 다시 쓰는 것도 가능하다. 오류 메시지가 가리키는 줄 번호를 기준으로 고치는 습관이 중요하다.
- javac는 경우에 따라 오류 하나가 다른 오류를 연쇄적으로 만들어 내기도 한다. 그래서 메시지 목록의 맨 위 오류부터 고치고 다시 컴파일하는 것이 안전하다.

## 배운 점
- 컴파일 오류는 단계별로 드러난다. 구문 오류를 고쳐야 이름·타입 오류가 보일 수 있다.
- public 클래스 이름은 파일 이름과 같아야 한다. 플랫폼에서는 파일이 `Main.java`이므로 `public class Main`이다.
- `cannot find symbol`은 `symbol:` 줄의 이름이 선언되지 않았다는 뜻이며, 철자와 대소문자 오타가 흔한 원인이다.
- 컴파일되는 것과 정답인 것은 다르다. 컴파일 후에는 출력 서식을 요구사항과 비교한다.
