

#include "global_functions.h"





// The main function that prints all combinations of
// size r in arr[] of size n. This function mainly
// uses combinationUtil()
/***********************************************************************************/
void printCombination(int arr[], int n, int r)
/***********************************************************************************/
{

	// A temporary array to store all combination
	// one by one
	int data[r];

	// Print all combination using temporary array 'data[]'
	combinationUtil(arr, n, r, 0, data, 0);
}

/* arr[]  ---> Input Array
   n      ---> Size of input array
   r      ---> Size of a combination to be printed
   index  ---> Current index in data[]
   data[] ---> Temporary array to store current combination
   i      ---> index of current element in arr[]     */

/***********************************************************************************/
void combinationUtil(int arr[], int n, int r, int index, int data[], int i)
/***********************************************************************************/
{
	// Current combination is ready, print it
	if (index == r) {
		for (int j = 0; j < r; j++)
			cout <<" "<< data[j];
		cout <<"\n";
		return;
	}

	// When no more elements are there to put in data[]
	if (i >= n)
		return;

	// current is included, put next at next location
	data[index] = arr[i];
	combinationUtil(arr, n, r, index + 1, data, i + 1);

	// current is excluded, replace it with next
	// (Note that i+1 is passed, but index is not changed)
	combinationUtil(arr, n, r, index, data, i + 1);
}




/***********************************************************************************/
int modulo(data *RAMSEY_instance,int k)
/***********************************************************************************/
// the function returns k mod q in the interval {0,...,q-1}
{

	int a = k%RAMSEY_instance->PARAM_SIZE_GRAPH >= 0 ? k%RAMSEY_instance->PARAM_SIZE_GRAPH : k%RAMSEY_instance->PARAM_SIZE_GRAPH + RAMSEY_instance->PARAM_SIZE_GRAPH;

	return a;
}



/***********************************************************************************/
int mapping(data *RAMSEY_instance,int i,int j)
/***********************************************************************************/
{

	if(j==i)
	{
		return -1;
	}

	int a = j-i % RAMSEY_instance->PARAM_SIZE_GRAPH >=0 ? j-i % RAMSEY_instance->PARAM_SIZE_GRAPH : j-i % RAMSEY_instance->PARAM_SIZE_GRAPH + RAMSEY_instance->PARAM_SIZE_GRAPH;
	int b = i-j % RAMSEY_instance->PARAM_SIZE_GRAPH >=0 ? i-j % RAMSEY_instance->PARAM_SIZE_GRAPH : i-j % RAMSEY_instance->PARAM_SIZE_GRAPH + RAMSEY_instance->PARAM_SIZE_GRAPH;
	return min(a, b) - 1;
}


/***********************************************************************************/
int mapping_h(data *RAMSEY_instance,int ktemp)
/***********************************************************************************/
{

	int k=ktemp;
	int kp = RAMSEY_instance->PARAM_SIZE_GRAPH - k;
	// fixed  according to k = min { i+j mod q, q - (i+j) mod q}
	int a = k%RAMSEY_instance->PARAM_SIZE_GRAPH >= 0 ? k%RAMSEY_instance->PARAM_SIZE_GRAPH : k%RAMSEY_instance->PARAM_SIZE_GRAPH + RAMSEY_instance->PARAM_SIZE_GRAPH;
	int b = kp%RAMSEY_instance->PARAM_SIZE_GRAPH >= 0 ? kp%RAMSEY_instance->PARAM_SIZE_GRAPH : kp%RAMSEY_instance->PARAM_SIZE_GRAPH + RAMSEY_instance->PARAM_SIZE_GRAPH;

	//    cout << "k\t" << k << "\tkp\t" << kp << "\ta\t" << a << "\tb\t" << b << endl;
	k = min(a,b);

	return k;
}



/***********************************************************************************/
int modulo(int a,int b)
/***********************************************************************************/
{
	return (a % b + b) % b;
}

/***********************************************************************************/
int compare_non_increasing(const void *p, const void *q)
/***********************************************************************************/
{
	double l = ((struct object *)p)->score;
	double r = ((struct object *)q)->score;
	return ((l < r)  ? 1:-1);
}

/***********************************************************************************/
int compare_non_decreasing(const void *p, const void *q)
/***********************************************************************************/
{
	double l = ((struct object *)p)->score;
	double r = ((struct object *)q)->score;
	return ((l > r)  ? 1:-1);
}

/***********************************************************************************/
void FILL_RAMSEY_LOOK_UP(data *RAMSEY_instance)
/***********************************************************************************/
{

	// Entry [k-3][l-k] is a bound on R(k,l), for 3<=k<=10 and k<=l<50; 0 = no value.

	// Upper bounds: Radziszowski, Small Ramsey Numbers, DS1 revision #18 (2026), Tables Ia, Ib and IIa.
	// Those of Table Ib (k>=4) include values that DS1 reports as unpublished.
	// R(3,l) for l>=24: Shearer, J. Combin. Theory B 53 (1991), alpha(G) >= t f(l-1) for triangle-free graphs of maximum
	// degree at most l-1, with f(0)=1 and f(d)=(1+(d^2-d)f(d-1))/(d^2+1). Hence R(3,l) <= floor((l-1)/f(l-1))+1.
	static const int UPPER[8][50]={
		{6,9,14,18,23,28,36,41,50,59,68,77,87,97,109,120,132,145,157,171,185,209,224,240,256,273,290,307,325,343,362,381,401,421,442,463,484,506,528,551,574,597,621,645,670,695,720},//k=3, l=3..49
		{18,25,40,58,79,105,135,170,210,256,307,364},//k=4, l=4..15
		{46,85,133,193,282,381,511,672,860,1081,1341},//k=5, l=5..15
		{160,270,423,651,944,1346,1855,2499,3301,4305},//k=6, l=6..15
		{492,832,1368,2119,3197,4665,6653,9260,12635},//k=7, l=7..15
		{1518,2662,4402,7040,10836,27485,41525,63609},//k=8, l=8..15
		{4956,8675,14631,38832,64864},//k=9, l=9..13
		{16064,45881,81123},//k=10, l=10..12
	};

	// Best lower bounds reported as of 31 December 2026: DS1 revision #18, https://www.ramseygraphs.org 
	// (graphs still under review included) and https://github.com/jamesal1/ramsey_records.
	// Used only with PARAM_K_CUTS=2, which is heuristic: an infeasible model then proves nothing.
	static const int LOWER[8][50]={
		{6,9,14,18,23,28,36,40,47,53,61,67,74,82,93,101,109,115,122,131,141,151,160,166,177,181,194,201,213,221,241,245,254,267,281,289,302,313,325,341,349,365,373,391,401,409,433},//k=3, l=3..49
		{18,25,36,49,59,73,92,106,128,148,169,190,214,235,256,280,301,322,343,364,385,458,464,511,518,529,542,554,572,602,632,573,762,617,776,789,942,674,956,969,980,995,1012,1025,1042,1062},//k=4, l=4..49
		{43,59,80,101,133,150,183,225,241,277,313,361,391,439,487,541,595,649,685,721,781,841,919,937,1129,1375,1833,966,1856,1873,1895,1915,1939,1963,1996,2016,2048,2092,2103,2142,2179,2229,2257,2317,2367},//k=5, l=5..49
		{102,116,138,183,204,269,295,347,360,413,454,548,772,710,878,888,1070,1080,1101,1123,1148,1191,1191,1214,1260,1289,1923,1934,2569,1974,2598,2621,2647,2690,2708,2733,2778,2800,2866,2892,2946,2960,3011,3059},//k=6, l=6..49
		{205,219,252,293,405,463,568,673,799,925,1054,1159,1282,1387,1495,1585,1690,1795,2635,2257,3121,1869,3158,3190,3221,3258,3349,3366,3398,3441,3554,3613,3781,3907,4075,4243,4327,4411,4600,4768,4852,5266,6148},//k=7, l=7..49
		{282,329,349,461,523,817,835,877,992,1121,1290,1453,1566,1734,1965,2133,2301,2720,3193,2505,3236,3373,4111,3265,4154,4189,4264,4271,4726,4417,5209,4484,5629,4853,6049,4901,6385,6054,6805,5105,7897,6145},//k=8, l=8..49
		{565,581,623,729,897,973,1225,1405,1621,1801,2089,2269,2593,2845,3061,3349,3565,3921,3321,4537,5353,8197,8503,3689,4017,4033,4201,4497,5713,5729,5769,5811,6465,6481,6521,6545,6721,6737,6777,6801,9793},//k=9, l=9..49
		{798,816,862,1005,1219,1450,1723,2257,2281,2542,2815,3088,3361,3634,3907,4180,3989,4105,6421,4497,4861,4657,4675,6769,6787,6817,6869,6961,6981,7070,7122,9025,9043,9073,9125,9183,9281,9761,9779,13057},//k=10, l=10..49
	};

	int **R=new int*[50];
	RAMSEY_instance->LOOK_UP_RAMSEY=R;
	for(int i=0; i<50; i++)
	{
		R[i]=new int[50];
		for(int j=0; j<50; j++){R[i][j]=-1;}
	}

	for(int i=1; i<50; i++)
	{
		R[1][i]=R[i][1]=1;
		if(i>1){R[2][i]=R[i][2]=i;}
	}

	// R(k,l) <= R(k-1,l)+R(k,l-1), with strict inequality if both terms are even (DS1, item 2.3.a)
	for(int k=3; k<50; k++)
	{
		for(int l=k; l<50; l++)
		{
			int best=(k<=10) ? UPPER[k-3][l-k] : 0;
			int a=R[k-1][l], b=R[k][l-1];
			if(a!=-1 && b!=-1 && a<=500000000 && b<=500000000)
			{
				int c=a+b-((a%2==0 && b%2==0) ? 1 : 0);
				if(best==0 || c<best){best=c;}
			}
			if(best>0){R[k][l]=R[l][k]=best;}
		}
	}

	if(RAMSEY_instance->PARAM_K_CUTS==2)
	{
		for(int k=3; k<=10; k++)
		{
			for(int l=k; l<50; l++)
			{
				int best=max(LOWER[k-3][l-k],max(R[k-1][l],R[k][l-1]));//R(k,l) does not decrease in k and in l
				R[k][l]=R[l][k]=best;
			}
		}
	}
}

/***********************************************************************************/
void memory_allocation(data *RAMSEY_instance)
/***********************************************************************************/
{

	RAMSEY_instance->subset=new int[RAMSEY_instance->PARAM_SIZE_GRAPH];
	RAMSEY_instance->data_subset=new int[RAMSEY_instance->PARAM_SIZE_GRAPH];


	RAMSEY_instance->CLIQUE_SOL=new double[RAMSEY_instance->PARAM_SIZE_GRAPH];
	RAMSEY_instance->CLIQUE_SOL_TEMP=new double[RAMSEY_instance->PARAM_SIZE_GRAPH];

	RAMSEY_instance->edge_fixing=new int*[RAMSEY_instance->PARAM_SIZE_GRAPH];

	for (int i = 0; i < RAMSEY_instance->PARAM_SIZE_GRAPH; i++)
	{
		RAMSEY_instance->edge_fixing[i]=new int[RAMSEY_instance->PARAM_SIZE_GRAPH];
	}


	RAMSEY_instance->CLIQUE_BLUE=new double[RAMSEY_instance->PARAM_SIZE_GRAPH];
	RAMSEY_instance->CLIQUE_RED=new double[RAMSEY_instance->PARAM_SIZE_GRAPH];


	RAMSEY_instance->edge_fixing_TEMP=new int*[RAMSEY_instance->PARAM_SIZE_GRAPH];
	for (int i = 0; i < RAMSEY_instance->PARAM_SIZE_GRAPH; i++)
	{
		RAMSEY_instance->edge_fixing_TEMP[i]=new int[RAMSEY_instance->PARAM_SIZE_GRAPH];
	}


}

/***********************************************************************************/
void memory_deallocation(data *RAMSEY_instance)
/***********************************************************************************/
{
	delete []RAMSEY_instance->subset;
	delete []RAMSEY_instance->data_subset;

	for (int i = 0; i < RAMSEY_instance->PARAM_SIZE_GRAPH; i++)
	{
		delete [] RAMSEY_instance->edge_fixing[i];
	}
	delete [] 	RAMSEY_instance->edge_fixing;

	for (int i = 0; i < RAMSEY_instance->PARAM_SIZE_GRAPH; i++)
	{
		delete [] RAMSEY_instance->edge_fixing_TEMP[i];
	}
	delete [] 	RAMSEY_instance->edge_fixing_TEMP;

	delete []RAMSEY_instance->CLIQUE_SOL;
	delete []RAMSEY_instance->CLIQUE_SOL_TEMP;

	delete []RAMSEY_instance->CLIQUE_BLUE;
	delete []RAMSEY_instance->CLIQUE_RED;

	// Free cuts memory
	free_cuts_data(&RAMSEY_instance->CUTS_M);
	free_cuts_data(&RAMSEY_instance->CUTS_N);

}


/***********************************************************************************/
int position_r(data *RAMSEY_instance, int i,int j)
/***********************************************************************************/
{
	return  RAMSEY_instance->PARAM_SIZE_GRAPH*i+j;
}

/***********************************************************************************/
int position_b(data *RAMSEY_instance, int i, int j)
/***********************************************************************************/
{
	return RAMSEY_instance->PARAM_SIZE_GRAPH*RAMSEY_instance->PARAM_SIZE_GRAPH +RAMSEY_instance->PARAM_SIZE_GRAPH*i+j;
}

/***********************************************************************************/
int position_theta(data *RAMSEY_instance)
/***********************************************************************************/
{
	return 2*RAMSEY_instance->PARAM_SIZE_GRAPH*RAMSEY_instance->PARAM_SIZE_GRAPH;
}


/***********************************************************************************/
int magic_formula(int K,int l)
/***********************************************************************************/
{

	//K is the size of clique size, l-1 is the target clique size
	int m=l-1;
	int alpha=(K/m)+1;
	int nalpha_1=m*alpha-K;
	int nalpha=(K-((nalpha_1-1)*(alpha-1)))/alpha;

	//	cout << "alpha\t"<< alpha << endl;
	//	cout << "n(alpha-1)\t"<<  nalpha_1  << endl;
	//	cout << "n(alpha)\t"<<  nalpha  << endl;
	//	cout << "magic function value\t" <<  nalpha_1*(alpha-1)*(alpha-2)/2+nalpha*(alpha-1)*(alpha)/2 << endl;

	return nalpha_1*(alpha-1)*(alpha-2)/2+nalpha*(alpha-1)*(alpha)/2;

}

/***********************************************************************************/
int magic_formula_bis(int K,int l)
/***********************************************************************************/
{

	double turan_exact = l*(l-1)/2.0 - 1;

	for (int i = 0; i < K-l; i++)
	{
		turan_exact = floor(turan_exact * (l+1+i)/(l-1+i));
	}

	return K*(K-1)/2 - turan_exact;
}


/***********************************************************************************/
int magic_formula_tris(int K,int l)
/***********************************************************************************/
{

	int value = floor( (1.0 - 1.0 / (l - 1)) * (K*K) / 2.0 ) ;

	return  K*(K-1)/2 - value;
}

/**********************************************************************************/
int randNum(int min,  int max)
/***********************************************************************************/
{
	return  rand()%(max-min + 1) + min;

}

/***********************************************************************************/
string cut_file_name(data *RAMSEY_instance, bool blue)
/***********************************************************************************/
{
	// MODEL 5 pools are keyed on LINEAR distances and must never be mixed with the circulant
	// pools of MODEL 3, so their names carry a _dist token.  Any other value of PARAM_ALGO builds
	// exactly the historic name, so old pools keep loading.
	const char *tag = (RAMSEY_instance->PARAM_ALGO == 5) ? "_dist" : "";

	stringstream filename_stream;
	filename_stream << "CUTS/t" << RAMSEY_instance->PARAM_SIZE_GRAPH
				<< "_m" << RAMSEY_instance->PARAM_M
				<< "_n" << RAMSEY_instance->PARAM_N
				<< "_id" << RAMSEY_instance->ID_TEST
				<< tag
				<< (blue ? "_blue.txt" : "_red.txt");
	return filename_stream.str();
}

/***********************************************************************************/
bool load_cuts_from_file(data *RAMSEY_instance, bool blue, cut_data *cuts, bool print_cuts)
/***********************************************************************************/
{
	const string filename = cut_file_name(RAMSEY_instance, blue);
	
	cout << "\nTrying to load cuts from file: " << filename << endl;
	
	// Open the file
	ifstream file(filename.c_str());
	if (!file.is_open())
	{
		// Preserve compatibility with the cut files that predate experiment IDs.
		stringstream legacy_filename;
		legacy_filename << "CUTS/t" << RAMSEY_instance->PARAM_SIZE_GRAPH
						<< "_k" << (blue ? RAMSEY_instance->PARAM_M : RAMSEY_instance->PARAM_N) << ".txt";
		file.open(legacy_filename.str().c_str());
		if (!file.is_open())
		{
			cout << "File not found: " << filename << endl;
			cuts->loaded = false;
			cuts->num_lines = 0;
			cuts->lines = NULL;
			cuts->has_clique_data = false;
			return false;
		}
		cout << "Using legacy cut file: " << legacy_filename.str() << endl;
	}
	
	vector<vector<int> > temp_cuts;
	vector<vector<int> > temp_cliques;
	string line;
	bool first_nonempty_line = true;
	cuts->has_clique_data = false;
	
	while (getline(file, line))
	{
		if (line.empty()) continue;
		if (first_nonempty_line && line == "# RAMSEY_DISTANCE_CLIQUE_V1")
		{
			first_nonempty_line = false;
			continue;
		}
		first_nonempty_line = false;
		
		vector<int> row, clique;
		const size_t delimiter = line.find('|');
		const string distance_part = line.substr(0, delimiter);
		const string clique_part = delimiter == string::npos ? string() : line.substr(delimiter + 1);
		istringstream iss(distance_part);
		int value;
		while (iss >> value)
		{
			row.push_back(value);
		}
		
		if (!row.empty())
		{
			temp_cuts.push_back(row);
			if (delimiter != string::npos)
			{
				istringstream clique_stream(clique_part);
				while (clique_stream >> value) clique.push_back(value);
				if (clique.empty())
				{
					cout << "Missing clique data in " << filename << endl;
					return false;
				}
				cuts->has_clique_data = true;
			}
			temp_cliques.push_back(clique);
		}
	}
	
	file.close();
	
	// Allocate the structure
	cuts->num_lines = temp_cuts.size();
	cuts->lines = new cut_line[cuts->num_lines];
	
	// Copy the data
	for (int i = 0; i < cuts->num_lines; i++)
	{
		cuts->lines[i].num_elements = temp_cuts[i].size();
		cuts->lines[i].values = new int[cuts->lines[i].num_elements];
		cuts->lines[i].clique_num_elements = 0;
		cuts->lines[i].clique_values = NULL;
		
		for (int j = 0; j < cuts->lines[i].num_elements; j++)
		{
			cuts->lines[i].values[j] = temp_cuts[i][j];
		}
		cuts->lines[i].clique_num_elements = temp_cliques[i].size();
		cuts->lines[i].clique_values = temp_cliques[i].empty() ? NULL : new int[temp_cliques[i].size()];
		for (size_t j = 0; j < temp_cliques[i].size(); ++j)
			cuts->lines[i].clique_values[j] = temp_cliques[i][j];
	}
	
	cuts->loaded = true;
	
	// Print information about loaded cuts
	cout << "Cuts loaded successfully!" << endl;
	cout << "Number of cuts: " << cuts->num_lines << endl;
	
	// Print cuts if requested
	if (print_cuts)
	{
		cout << "\n=== CUT DETAILS ===" << endl;
		for (int i = 0; i < cuts->num_lines; i++)
		{
			cout << "Cut " << i << " (" << cuts->lines[i].num_elements << " elements): ";
			for (int j = 0; j < cuts->lines[i].num_elements; j++)
			{
				cout << cuts->lines[i].values[j];
				if (j < cuts->lines[i].num_elements - 1)
				{
					cout << " ";
				}
			}
			cout << endl;
		}
		cout << "===================\n" << endl;
	}
	
	return true;
}

/***********************************************************************************/
void free_cuts_data(cut_data *cuts)
/***********************************************************************************/
{
	if (cuts->loaded && cuts->lines != NULL)
	{
		for (int i = 0; i < cuts->num_lines; i++)
		{
			if (cuts->lines[i].values != NULL)
			{
				delete[] cuts->lines[i].values;
			}
			if (cuts->lines[i].clique_values != NULL)
			{
				delete[] cuts->lines[i].clique_values;
			}
		}
		delete[] cuts->lines;
		cuts->lines = NULL;
	}
	
	cuts->num_lines = 0;
	cuts->loaded = false;
	cuts->has_clique_data = false;
}
