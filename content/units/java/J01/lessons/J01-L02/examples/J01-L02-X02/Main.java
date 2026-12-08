// 값의 크기에 따라 javac가 서로 다른 적재 명령을 고르는 것을 javap로 확인할 프로그램이다.
// 실행 결과는 평범하지만, 같은 int 대입이 바이트코드에서는 네 가지 모양이 된다.
public class Main {
    public static void main(String[] args) {
        int tiny = 5;          // -1 ~ 5: 피연산자 없는 전용 명령
        int small = 100;       // -128 ~ 127: 1바이트 피연산자
        int medium = 1000;     // -32768 ~ 32767: 2바이트 피연산자
        int large = 100000;    // 그보다 크면 상수 풀에 저장하고 번호로 참조
        System.out.println(tiny);
        System.out.println(small);
        System.out.println(medium);
        System.out.println(large);
    }
}
