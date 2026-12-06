public class MaxFinder {
    public static int max(int[] values) {
        if (values.length == 0) {
            throw new IllegalArgumentException("빈 배열");
        }
        int best = values[0];
        for (int i = 1; i < values.length - 1; i++) {
            if (values[i] > best) {
                best = values[i];
            }
        }
        return best;
    }
}
