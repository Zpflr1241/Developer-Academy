public class Main {
    public static void main(String[] args) {
        // 진법 접두사: 모두 10진수 값으로 출력된다
        System.out.println(255);
        System.out.println(0xFF);
        System.out.println(0b1111_1111);
        System.out.println(0377);

        // 밑줄은 읽기 좋게 나눌 뿐 값에는 영향이 없다
        int million = 1_000_000;
        System.out.println(million);

        // 접미사로 리터럴의 타입을 정한다
        long big = 3_000_000_000L;
        float f = 1.5F;
        double d = 1.5;
        System.out.println(big);
        System.out.println(f + " " + d);

        // 문자 리터럴은 16비트 정수 값을 가진다
        char c = 'A';
        char u = '\u0041';       // 같은 문자를 유니코드 이스케이프로 적었다
        System.out.println(c == u);
        System.out.println(c + 1);
    }
}
