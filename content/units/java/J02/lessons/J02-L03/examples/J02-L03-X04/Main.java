public class Main {
    public static void main(String[] args) {
        int max = Integer.MAX_VALUE;
        System.out.println("검사 전: " + (max + 1));
        int checked = Math.addExact(max, 1);
        System.out.println("검사 후: " + checked);
    }
}
