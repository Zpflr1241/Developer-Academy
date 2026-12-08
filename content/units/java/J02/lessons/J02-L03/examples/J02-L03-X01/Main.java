public class Main {
    public static void main(String[] args) {
        // 확대 변환은 값을 유지하지만, 정밀도를 잃는 경우가 있다
        int i = 16_777_217;
        float fi = i;
        System.out.println(i + " -> " + (int) fi);

        long l = 123_456_789_012_345_678L;
        double dl = l;
        System.out.println(l + " -> " + (long) dl);

        int small = 100;
        float ok = small;
        System.out.println(ok);

        // 이항 연산에서 byte와 short는 int로 승격된다
        byte b1 = 100;
        byte b2 = 100;
        int sum = b1 + b2;
        System.out.println(sum);

        // 피연산자 중 하나가 long, float, double이면 그 타입으로 승격된다
        long promoted = 1 + 2L;
        double mixed = 1 + 0.5;
        System.out.println(promoted + " " + mixed);
        System.out.println(5 / 2 + " " + 5 / 2.0);
    }
}
