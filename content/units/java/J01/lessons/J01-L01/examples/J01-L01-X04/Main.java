// javac는 통과하지만 JVM이 실행하는 도중에 실패하는 프로그램이다.
// 정수를 0으로 나누는 것은 문법과 타입 면에서 올바른 식이므로 컴파일된다.
public class Main {
    public static void main(String[] args) {
        int total = 90;
        int people = 0;
        System.out.println("나눗셈 직전");
        // int 나눗셈의 제수가 0이면 실행 시점에 ArithmeticException이 발생한다
        System.out.println(total / people);
        System.out.println("이 줄은 실행되지 않는다");
    }
}
