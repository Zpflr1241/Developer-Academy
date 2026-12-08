public class Main {
    public static void main(String[] args) {
        // 2의 보수 비트열을 그대로 출력한다 (앞쪽 0은 생략된다)
        System.out.println("5 = " + Integer.toBinaryString(5));
        System.out.println("-5 = " + Integer.toBinaryString(-5));
        System.out.println("-1 = " + Integer.toBinaryString(-1));

        int min = Integer.MIN_VALUE;
        System.out.println("MIN = " + Integer.toBinaryString(min));

        // 최솟값에는 짝이 되는 양수가 없어서 부호 반전과 절댓값이 자기 자신으로 돌아온다
        System.out.println("-MIN        = " + (-min));
        System.out.println("abs(MIN)    = " + Math.abs(min));
        System.out.println("-(MIN + 1)  = " + (-(min + 1)));
    }
}
