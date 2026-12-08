public class Main {
    public static void main(String[] args) {
        // 선언과 대입을 나눌 수 있다. 읽기 전에 반드시 값이 들어가 있어야 한다.
        int count;
        count = 3;
        System.out.println(count);

        // 한 줄에 여러 변수를 선언할 수 있고, 각 변수는 따로 초기화한다
        int x = 1, y, z = 3;
        y = x + z;
        System.out.println(x + " " + y + " " + z);

        // 값을 나중에 한 번만 정하는 final 변수
        final int limit;
        limit = y * 10;
        System.out.println(limit);

        // 이전 값을 읽어 다시 대입하는 것은 일반 변수에서 허용된다
        count = count + 1;
        System.out.println(count);
    }
}
