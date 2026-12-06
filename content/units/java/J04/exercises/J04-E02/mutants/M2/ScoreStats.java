public class ScoreStats {
    /** scores 중 가장 큰 값. 빈 배열이면 -1. */
    public static int max(int[] scores) {
        if (scores.length == 0) {
            return -1;
        }
        int best = scores[0];
        for (int i = 0; i < scores.length - 1; i++) {
            if (scores[i] > best) {
                best = scores[i];
            }
        }
        return best;
    }

    /** scores의 평균. 빈 배열이면 0.0. */
    public static double average(int[] scores) {
        if (scores.length == 0) {
            return 0.0;
        }
        int sum = 0;
        for (int score : scores) {
            sum += score;
        }
        return (double) sum / scores.length;
    }

    /** scores 중 threshold 이상인 원소의 개수. 빈 배열이면 0. */
    public static int countAtLeast(int[] scores, int threshold) {
        int count = 0;
        for (int score : scores) {
            if (score >= threshold) {
                count++;
            }
        }
        return count;
    }
}
