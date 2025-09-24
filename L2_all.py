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

def get_all(output_file_directory, conllu_file, a_treebank):

    if not os.path.exists(output_file_directory):
        os.makedirs(output_file_directory)

    LDS_file = output_file_directory + '/' + conllu_file.split('.')[0] + '_data_output.txt'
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

    with open(LDS_file, mode='w', encoding='utf-8') as LDS_data:
        print('sent_id' + '\t' + 'sent_text' + '\t' + 'clause_n' + '\t' + 'lds_n' + '\t' +
              'word_n' + '\t' + 'text_lds' + '\t' + 'MDD_sentence' + '\t' + 'MHD_sentence', file=LDS_data)  # header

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

                print(sentence.id + '\t' + sentence.text + '\t' + str(clause_n_sentence) + '\t' + str(lds_n) + '\t' + str(sentence.n_word_no_punct) + '\t' + str(lds_form) + '\t' + str(sentence.MDD_sentence) + '\t' + str(sentence.MHD_sentence), file=LDS_data)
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

        return lds_n_text, word_n, clause_n, sentence_n, MDD, MHD, sentences_lemma, pocet_plnovyzn

def main(file_directory, output_file_directory):

    conllu_file_list = list(filter(lambda x: '.conllu' in x, os.listdir(file_directory)))
    if not os.path.exists(output_file_directory):
        os.makedirs(output_file_directory)
    output_file = output_file_directory + '/' + '00_overall_output.txt'

    with open(output_file, mode='w', encoding='utf-8') as data_to_write:
        print('file' + '\t' + 'sentence_n' + '\t' + 'clause_n' + '\t' + 'lds_n'
              + '\t' + 'word_n' + '\t' + 'ASL_words' + '\t' + 'ASL_C'
              + '\t' + 'ACL_words' + '\t' + 'ACL_LDS' + '\t' + 'ALDSL'
              + '\t' + 'MDD' + '\t' + 'MHD' + '\t' + 'LexD'
              + '\t' + 'MATTR', file=data_to_write)  # header

        for conllu_file in conllu_file_list:
            a_treebank = SUD_parser.load_treebank(file_directory + '/' + conllu_file)
            if a_treebank.good_one:
                lds_n_text, word_n, clause_n, sentence_n, MDD, MHD, sentences_lemma, pocet_plnovyzn = get_all(output_file_directory, conllu_file, a_treebank)
                MATTR_soubor = calculate_MATTR_selection(sentences_lemma)

                ALDSL = word_n / lds_n_text
                ASL_C = clause_n / sentence_n
                ASL_words = word_n / sentence_n
                ACL_LDS = lds_n_text / clause_n
                ACL_words = word_n / clause_n
                lex_density = pocet_plnovyzn / word_n
                MATTR = MATTR_soubor

                print(conllu_file + '\t' + str(sentence_n) + '\t' + str(clause_n) + '\t' + str(lds_n_text)
                      + '\t' + str(word_n) + '\t' + str(ASL_words) + '\t' + str(ASL_C) + '\t' + str(ACL_words)
                      + '\t' + str(ACL_LDS) + '\t' + str(ALDSL) + '\t' + str(MDD) + '\t' + str(MHD)
                      + '\t' + str(lex_density) + '\t' + str(MATTR), file=data_to_write)


# folder containing SUD conllu files to be processed
kat = ['prepisy_SUD', 'REF_CZ', 'SUD_A1', 'SUD_A2', 'SUD_B1', 'SUD_B2', 'SUD_C1', 'SUD_neslovanske_A1', 'SUD_neslovanske_A2',
       'SUD_neslovanske_B1', 'SUD_neslovanske_B2', 'SUD_neslovanske_C1', 'SUD_slovanske_A1', 'SUD_slovanske_A2', 'SUD_slovanske_B1',
       'SUD_slovanske_B2', 'SUD_slovanske_C1']
for k in kat:
    print(f'Starting with {k}')
    file_directory = f'C:/Users/nogol/OneDrive - Ostravská univerzita/Dokumenty/QL/L2_all/SUD_conllu_files/{k}'
    output_file_directory = f'C:/Users/nogol/OneDrive - Ostravská univerzita/Dokumenty/QL/L2_all/vysledky/{k}'


    main(file_directory, output_file_directory)
