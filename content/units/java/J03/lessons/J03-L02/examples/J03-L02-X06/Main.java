public class Main {
    public static void main(String[] args) {
        // 관찰 1: double 누적은 1.0과 정확히 같아지지 않는다. 상한 12회로 관찰만 한다.
        double x = 0.0;
        int steps = 0;
        while (x != 1.0 && steps < 12) {
            x += 0.1;
            steps++;
            if (steps >= 9) {
                System.out.println("steps=" + steps + " x=" + x);
            }
        }
        System.out.println("x==1.0 : " + (x == 1.0));

        // 관찰 2: i <= Integer.MAX_VALUE는 int 값 모두에게 참이다. 상한 6회로 관찰한다.
        int i = Integer.MAX_VALUE - 2;
        int guard = 0;
        while (i <= Integer.MAX_VALUE && guard < 6) {
            System.out.println("i=" + i);
            i++;
            guard++;
        }
    }
}
