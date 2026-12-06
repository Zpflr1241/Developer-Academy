public class Main {
    public static void main(String[] args) {
        int[] data = {4, 8, 15};
        int sum = 0;
        // 조건이 <= 이므로 마지막 반복에서 i == 3이 된다
        for (int i = 0; i <= data.length; i++) {
            System.out.println("i = " + i);
            sum += data[i];
        }
        System.out.println(sum);
    }
}
