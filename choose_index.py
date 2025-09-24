import os
import SUD_parser

def calculate_ttr(words_window):
    unique_words = set(words_window)
    ttr = len(unique_words) / len(words_window)
    return ttr


def create_word_windows(words_list, window_size, step_size):
    windows = []

    for i in range(0, len(words_list) - window_size + 1, step_size):
        window = words_list[i:i + window_size]
        windows.append(window)

    return windows

def calculate_MATTR(a_treebank):

    # Window parameters
    window_size = 50  # Size of each window (number of words)
    step_size = 1  # How many words to move the window by

    words_list = a_treebank.text_lemma.split()

    # Create word windows and calculate TTR for each window
    word_windows = create_word_windows(words_list, window_size, step_size)
    window_ttr_values = [calculate_ttr(window) for window in word_windows]
    if len(window_ttr_values) == 0:
        window_avg = 0
    else:
        window_avg = sum(window_ttr_values) / len(window_ttr_values)

    return window_avg

def calculate_MATTR_selection(chosen_sentences):

    # Window parameters
    window_size = 50  # Size of each window (number of words)
    step_size = 1  # How many words to move the window by

    words_list = chosen_sentences.split()

    # Create word windows and calculate TTR for each window
    word_windows = create_word_windows(words_list, window_size, step_size)
    window_ttr_values = [calculate_ttr(window) for window in word_windows]
    if len(window_ttr_values) == 0:
        window_avg = 0
    else:
        window_avg = sum(window_ttr_values) / len(window_ttr_values)

    return window_avg

def get_all(a_treebank):

    word_n = 0
    lds_n_text = 0
    clause_n = 0
    sentence_n = 0
    DD_vsechny = 0
    dependent_word_n = 0
    HD_vsechny = 0
    dep_H_word_n = 0
    sentences_lemma = ""
    pocet_plnovyzn = 0

    for sentence in a_treebank.sentence_list:
        lds_form = []
        lds_n = 0
        clause_n_sentence = 0
        if sentence.root_good:
            sentence_n += 1
            sentences_lemma += sentence.lemma + ' '
            pocet_plnovyzn += sentence.pocet_plnovyzn
            word_n += sentence.n_word_no_punct
            DD_vsechny += sentence.sum_of_DD
            HD_vsechny += sentence.sum_of_HD
            dependent_word_n += sentence.num_depend_word
            dep_H_word_n += sentence.num_depend_word_h
            clause_n_sentence += sentence.length_by_clause
            clause_n += sentence.length_by_clause
            for clause in sentence.clause_list:
                lds_n += clause.pocet_LDS
                for lds in clause.LDS_list:
                    lds_form.append(lds.word_form)

            lds_n_text += lds_n

        else:
            continue

    if DD_vsechny != 0:
        MDD = DD_vsechny / dependent_word_n
    else:
        MDD = 0

    if HD_vsechny != 0:
        MHD = HD_vsechny / dep_H_word_n
    else:
        MHD = 0
    #print(sentences_lemma)
    return lds_n_text, word_n, clause_n, sentence_n, MDD, MHD, sentences_lemma, pocet_plnovyzn

def main(file_directory, output_file_directory, chosen_index):

    conllu_file_list = list(filter(lambda x: '.conllu' in x, os.listdir(file_directory)))
    if not os.path.exists(output_file_directory):
        os.makedirs(output_file_directory)

    output_file = output_file_directory + '/' + '00_' + chosen_index + '_output.txt'


    with open(output_file, mode='w', encoding='utf-8') as data_to_write:
        print('file' + '\t' + 'sentence_n' + '\t' + 'word_n' + '\t' + chosen_index, file=data_to_write)  # header

        for conllu_file in conllu_file_list:
            a_treebank = SUD_parser.load_treebank(file_directory + '/' + conllu_file)
            if a_treebank.good_one:
                lds_n_text, word_n, clause_n, sentence_n, MDD, MHD, sentences_lemma, pocet_plnovyzn = get_all(a_treebank)
                MATTR_soubor = calculate_MATTR_selection(sentences_lemma)


                ALDSL = word_n / lds_n_text
                ASL_C = clause_n / sentence_n
                ASL_words = word_n / sentence_n
                ACL_LDS = lds_n_text / clause_n
                ACL_words = word_n / clause_n
                lex_density = pocet_plnovyzn / word_n
                MATTR = MATTR_soubor

                metrics = {
                    'ALDSL': ALDSL,
                    'ASL_C': ASL_C,
                    'ASL_words': ASL_words,
                    'ACL_LDS': ACL_LDS,
                    'ACL_words': ACL_words,
                    'lex_density': lex_density,
                    'MATTR': MATTR,
                }
                print(conllu_file + '\t' + str(sentence_n) + '\t' + str(word_n) + '\t' + str(metrics.get(chosen_index)), file=data_to_write)

# Choose from 'ALDSL', 'ASL_C', 'ASL_words', 'ACL_LDS', 'ACL_words', 'lex_density', 'MATTR'
chosen_index = 'MATTR'

file_directory = 'C:/Users/nogol/OneDrive - Ostravská univerzita/Dokumenty/QL/SGS2/REF_CZ/conllu_SUD'
output_file_directory = f'C:/Users/nogol/OneDrive - Ostravská univerzita/Dokumenty/QL/SGS2/REF_CZ/vysledky'

main(file_directory, output_file_directory, chosen_index)